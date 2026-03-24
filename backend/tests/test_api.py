import os
import sys
from pathlib import Path

from fastapi.testclient import TestClient


BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

os.environ["SASENS_FORCE_FALLBACK"] = "1"

from app.main import app  # noqa: E402


def test_healthcheck() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_analyze_and_history_flow() -> None:
    client = TestClient(app)

    analyze_response = client.post(
        "/analyze",
        json={"text": "O produto foi bom e excelente."},
    )
    assert analyze_response.status_code == 200
    data = analyze_response.json()
    assert data["label"] in {"positivo", "negativo", "neutro"}
    assert "explanation" in data

    history_response = client.get("/history?limit=5")
    assert history_response.status_code == 200
    history_data = history_response.json()
    assert "items" in history_data
    assert len(history_data["items"]) >= 1


def test_analyze_rejects_empty_text() -> None:
    client = TestClient(app)
    response = client.post("/analyze", json={"text": "   "})
    assert response.status_code == 422


def test_trends_endpoint() -> None:
    client = TestClient(app)

    client.post("/analyze", json={"text": "Muito bom, gostei demais!"})
    client.post("/analyze", json={"text": "Pessimo atendimento, odiei."})

    trends_response = client.get("/trends?days=7")
    assert trends_response.status_code == 200

    payload = trends_response.json()
    assert payload["days"] == 7
    assert "points" in payload

    if payload["points"]:
        first_point = payload["points"][0]
        assert {"date", "positivo", "negativo", "neutro", "total"} <= set(
            first_point.keys()
        )


def test_feedback_and_metrics_flow() -> None:
    client = TestClient(app)

    analyze_response = client.post(
        "/analyze",
        json={"text": "Gostei bastante do resultado."},
    )
    assert analyze_response.status_code == 200
    analysis_id = analyze_response.json()["id"]

    feedback_response = client.post(
        "/feedback",
        json={"analysis_id": analysis_id, "vote": "like"},
    )
    assert feedback_response.status_code == 200
    payload = feedback_response.json()
    assert payload["analysis_id"] == analysis_id
    assert payload["vote"] == "like"

    update_feedback_response = client.post(
        "/feedback",
        json={"analysis_id": analysis_id, "vote": "dislike"},
    )
    assert update_feedback_response.status_code == 200
    assert update_feedback_response.json()["vote"] == "dislike"

    metrics_response = client.get("/metrics")
    assert metrics_response.status_code == 200
    metrics_payload = metrics_response.json()
    assert {"total_feedbacks", "likes", "dislikes", "like_rate", "by_label"} <= set(
        metrics_payload.keys()
    )
    assert len(metrics_payload["by_label"]) == 3
    assert {"label", "total_feedbacks", "likes", "dislikes", "like_rate"} <= set(
        metrics_payload["by_label"][0].keys()
    )


def test_feedback_rejects_invalid_analysis() -> None:
    client = TestClient(app)
    response = client.post(
        "/feedback",
        json={"analysis_id": 999999, "vote": "like"},
    )
    assert response.status_code == 404


def test_training_export_works() -> None:
    client = TestClient(app)
    analyze_response = client.post("/analyze", json={"text": "Excelente suporte ao cliente"})
    analysis_id = analyze_response.json()["id"]
    client.post("/feedback", json={"analysis_id": analysis_id, "vote": "like"})

    export_response = client.post("/training/export")
    assert export_response.status_code == 200
    payload = export_response.json()
    assert {"file_path", "total_samples", "from_likes", "from_corrected_labels"} <= set(
        payload.keys()
    )
    assert payload["total_samples"] >= 1
