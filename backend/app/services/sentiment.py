import logging
import os
from dataclasses import dataclass

from app.model_registry import get_active_model_path

logger = logging.getLogger(__name__)


@dataclass
class SentimentResult:
    label: str
    score: float
    explanation: str


class SentimentService:
    """
    Uses a local Hugging Face model as primary analyzer.
    Falls back to lightweight heuristics if model/dependencies are unavailable.
    """

    MODEL_ID = "cardiffnlp/twitter-xlm-roberta-base-sentiment"

    def __init__(self) -> None:
        self._pipeline = None
        self._using_fallback = False
        self._model_source = self.MODEL_ID
        self._load_model()

    def _load_model(self) -> None:
        force_fallback = os.getenv("SASENS_FORCE_FALLBACK", "0") == "1"
        if force_fallback:
            self._using_fallback = True
            logger.warning("SASENS_FORCE_FALLBACK=1 -> using heuristic fallback")
            return

        try:
            from transformers import pipeline

            active_local_model = get_active_model_path()
            model_ref = active_local_model or self.MODEL_ID
            self._pipeline = pipeline(
                task="sentiment-analysis",
                model=model_ref,
                tokenizer=model_ref,
            )
            self._pipeline("Teste de aquecimento do modelo.")
            self._model_source = model_ref
            logger.info("Loaded sentiment model: %s", model_ref)
        except Exception as exc:  # pragma: no cover - depends on local environment
            self._using_fallback = True
            logger.warning(
                "Failed to load HF model, fallback enabled. Error: %s",
                exc,
            )

    def reload(self) -> None:
        self._pipeline = None
        self._using_fallback = False
        self._model_source = self.MODEL_ID
        self._load_model()

    def analyze(self, text: str) -> SentimentResult:
        if self._pipeline and not self._using_fallback:
            output = self._pipeline(text)[0]
            label, score = self._map_hf_output(output)
            explanation = self._build_explanation(label, score, text)
            return SentimentResult(label=label, score=score, explanation=explanation)

        label, score = self._heuristic_analyze(text)
        explanation = self._build_explanation(label, score, text)
        return SentimentResult(label=label, score=score, explanation=explanation)

    def _map_hf_output(self, output: dict) -> tuple[str, float]:
        raw_label = str(output.get("label", "")).lower()
        score = float(output.get("score", 0.5))

        if raw_label in {"label_2", "positive", "positivo"}:
            return "positivo", score
        if raw_label in {"label_0", "negative", "negativo"}:
            return "negativo", score
        return "neutro", score

    def _heuristic_analyze(self, text: str) -> tuple[str, float]:
        positive_words = {
            "bom",
            "otimo",
            "excelente",
            "feliz",
            "maravilhoso",
            "amei",
            "incrivel",
            "recomendo",
        }
        negative_words = {
            "ruim",
            "pessimo",
            "horrivel",
            "triste",
            "odiei",
            "fraco",
            "problema",
            "decepcionado",
        }

        words = {
            token.strip(".,!?;:").lower()
            for token in text.split()
            if token.strip(".,!?;:")
        }
        pos_hits = len(words & positive_words)
        neg_hits = len(words & negative_words)

        if pos_hits > neg_hits:
            return "positivo", min(0.55 + 0.1 * pos_hits, 0.95)
        if neg_hits > pos_hits:
            return "negativo", min(0.55 + 0.1 * neg_hits, 0.95)
        return "neutro", 0.5

    def _build_explanation(self, label: str, score: float, text: str) -> str:
        strong = score >= 0.75
        medium = 0.6 <= score < 0.75
        text_size = len(text.split())
        detail = "texto curto" if text_size < 8 else "texto mais detalhado"

        if label == "positivo":
            tone = "tom predominantemente positivo"
            confidence = "alta confianca" if strong else "confianca moderada" if medium else "baixa confianca"
            return f"{tone}, com {confidence} ({detail})."
        if label == "negativo":
            tone = "tom predominantemente negativo"
            confidence = "alta confianca" if strong else "confianca moderada" if medium else "baixa confianca"
            return f"{tone}, com {confidence} ({detail})."

        if strong:
            nuance = "sem polaridade clara"
        elif medium:
            nuance = "com sinais mistos"
        else:
            nuance = "com neutralidade incerta"
        return f"tom neutro, {nuance} ({detail})."
