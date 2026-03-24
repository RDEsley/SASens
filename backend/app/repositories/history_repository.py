from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from app.database import get_connection


class HistoryRepository:
    def create(self, text: str, label: str, score: float, explanation: str) -> dict:
        created_at = datetime.now(tz=timezone.utc).isoformat()
        with get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO analyses (text, label, score, explanation, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (text, label, score, explanation, created_at),
            )
            conn.commit()
            analysis_id = cursor.lastrowid
        return {
            "id": analysis_id,
            "text": text,
            "label": label,
            "score": score,
            "explanation": explanation,
            "created_at": created_at,
        }

    def list(self, limit: int = 20, label: Optional[str] = None) -> list[dict]:
        query = """
            SELECT id, text, label, score, explanation, created_at
            FROM analyses
        """
        params: list[object] = []

        if label:
            query += " WHERE label = ?"
            params.append(label)

        query += " ORDER BY id DESC LIMIT ?"
        params.append(limit)

        with get_connection() as conn:
            rows = conn.execute(query, params).fetchall()

        return [dict(row) for row in rows]

    def trends(self, days: int = 7) -> list[dict]:
        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT
                    DATE(created_at) AS date,
                    SUM(CASE WHEN label = 'positivo' THEN 1 ELSE 0 END) AS positivo,
                    SUM(CASE WHEN label = 'negativo' THEN 1 ELSE 0 END) AS negativo,
                    SUM(CASE WHEN label = 'neutro' THEN 1 ELSE 0 END) AS neutro,
                    COUNT(*) AS total
                FROM analyses
                WHERE DATE(created_at) >= DATE('now', ?)
                GROUP BY DATE(created_at)
                ORDER BY DATE(created_at) ASC
                """,
                (f"-{days - 1} day",),
            ).fetchall()

        return [dict(row) for row in rows]

    def analysis_exists(self, analysis_id: int) -> bool:
        with get_connection() as conn:
            row = conn.execute(
                "SELECT 1 FROM analyses WHERE id = ? LIMIT 1",
                (analysis_id,),
            ).fetchone()
        return row is not None

    def upsert_feedback(
        self,
        analysis_id: int,
        vote: str,
        corrected_label: Optional[str] = None,
    ) -> dict:
        created_at = datetime.now(tz=timezone.utc).isoformat()
        updated_at = created_at
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO feedback (analysis_id, vote, corrected_label, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(analysis_id) DO UPDATE SET
                    vote = excluded.vote,
                    corrected_label = excluded.corrected_label,
                    updated_at = excluded.updated_at
                """,
                (analysis_id, vote, corrected_label, created_at, updated_at),
            )
            conn.commit()
            row = conn.execute(
                """
                SELECT id, analysis_id, vote, corrected_label, created_at, updated_at
                FROM feedback
                WHERE analysis_id = ?
                """,
                (analysis_id,),
            ).fetchone()
        return dict(row)

    def feedback_metrics(self) -> dict:
        with get_connection() as conn:
            row = conn.execute(
                """
                SELECT
                    COUNT(*) AS total_feedbacks,
                    SUM(CASE WHEN vote = 'like' THEN 1 ELSE 0 END) AS likes,
                    SUM(CASE WHEN vote = 'dislike' THEN 1 ELSE 0 END) AS dislikes
                FROM feedback
                """
            ).fetchone()
            rows_by_label = conn.execute(
                """
                SELECT
                    a.label AS label,
                    COUNT(f.id) AS total_feedbacks,
                    SUM(CASE WHEN f.vote = 'like' THEN 1 ELSE 0 END) AS likes,
                    SUM(CASE WHEN f.vote = 'dislike' THEN 1 ELSE 0 END) AS dislikes
                FROM feedback f
                JOIN analyses a ON a.id = f.analysis_id
                GROUP BY a.label
                """
            ).fetchall()

        total_feedbacks = int(row["total_feedbacks"] or 0)
        likes = int(row["likes"] or 0)
        dislikes = int(row["dislikes"] or 0)
        like_rate = round((likes / total_feedbacks) * 100, 2) if total_feedbacks else 0.0
        by_label_map = {
            str(item["label"]): {
                "label": str(item["label"]),
                "total_feedbacks": int(item["total_feedbacks"] or 0),
                "likes": int(item["likes"] or 0),
                "dislikes": int(item["dislikes"] or 0),
            }
            for item in rows_by_label
        }

        by_label: list[dict] = []
        for label in ("positivo", "negativo", "neutro"):
            values = by_label_map.get(
                label,
                {
                    "label": label,
                    "total_feedbacks": 0,
                    "likes": 0,
                    "dislikes": 0,
                },
            )
            values["like_rate"] = (
                round((values["likes"] / values["total_feedbacks"]) * 100, 2)
                if values["total_feedbacks"]
                else 0.0
            )
            by_label.append(values)

        return {
            "total_feedbacks": total_feedbacks,
            "likes": likes,
            "dislikes": dislikes,
            "like_rate": like_rate,
            "by_label": by_label,
        }

    def export_training_dataset(self, target_dir: Path) -> dict:
        target_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now(tz=timezone.utc).strftime("%Y%m%d_%H%M%S")
        file_path = target_dir / f"training_dataset_{timestamp}.jsonl"

        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT
                    a.text AS text,
                    a.label AS predicted_label,
                    f.vote AS vote,
                    f.corrected_label AS corrected_label
                FROM feedback f
                JOIN analyses a ON a.id = f.analysis_id
                """
            ).fetchall()

        from_likes = 0
        from_corrected_labels = 0
        total_samples = 0
        with file_path.open("w", encoding="utf-8") as output:
            for row in rows:
                corrected_label = row["corrected_label"]
                vote = row["vote"]
                predicted_label = row["predicted_label"]

                if corrected_label:
                    label = corrected_label
                    from_corrected_labels += 1
                elif vote == "like":
                    label = predicted_label
                    from_likes += 1
                else:
                    continue

                output.write(
                    json.dumps(
                        {
                            "text": row["text"],
                            "label": label,
                        },
                        ensure_ascii=False,
                    )
                    + "\n"
                )
                total_samples += 1

        return {
            "file_path": str(file_path),
            "total_samples": total_samples,
            "from_likes": from_likes,
            "from_corrected_labels": from_corrected_labels,
        }
