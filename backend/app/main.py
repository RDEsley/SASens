from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.model_registry import activate_version, list_versions_with_state
from app.repositories.history_repository import HistoryRepository
from app.schemas import (
    ActivateModelRequest,
    AnalyzeRequest,
    AnalyzeResponse,
    ModelRegistryResponse,
    FeedbackMetricsResponse,
    FeedbackRequest,
    FeedbackResponse,
    HistoryResponse,
    TrainingExportResponse,
    TrendsResponse,
)
from app.services.sentiment import SentimentService


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="SASENS API",
    description="API para analise de sentimento de mensagens e postagens.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

history_repository = HistoryRepository()
sentiment_service = SentimentService()
init_db()
TRAINING_EXPORT_DIR = Path(__file__).resolve().parent.parent / "data" / "training"


@app.get("/health")
def healthcheck() -> dict:
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(payload: AnalyzeRequest) -> AnalyzeResponse:
    try:
        result = sentiment_service.analyze(payload.text)
        record = history_repository.create(
            text=payload.text,
            label=result.label,
            score=result.score,
            explanation=result.explanation,
        )
        return AnalyzeResponse(**record)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Falha ao analisar o texto.") from exc


@app.get("/history", response_model=HistoryResponse)
def get_history(
    limit: int = Query(default=20, ge=1, le=100),
    label: str | None = Query(default=None, pattern="^(positivo|negativo|neutro)$"),
) -> HistoryResponse:
    items = history_repository.list(limit=limit, label=label)
    return HistoryResponse(items=[AnalyzeResponse(**item) for item in items])


@app.get("/trends", response_model=TrendsResponse)
def get_trends(days: int = Query(default=7, ge=1, le=90)) -> TrendsResponse:
    points = history_repository.trends(days=days)
    return TrendsResponse(days=days, points=points)


@app.post("/feedback", response_model=FeedbackResponse)
def submit_feedback(payload: FeedbackRequest) -> FeedbackResponse:
    if not history_repository.analysis_exists(payload.analysis_id):
        raise HTTPException(status_code=404, detail="Analise nao encontrada.")

    feedback = history_repository.upsert_feedback(
        analysis_id=payload.analysis_id,
        vote=payload.vote,
        corrected_label=payload.corrected_label,
    )
    return FeedbackResponse(**feedback)


@app.get("/metrics", response_model=FeedbackMetricsResponse)
def get_metrics() -> FeedbackMetricsResponse:
    metrics = history_repository.feedback_metrics()
    return FeedbackMetricsResponse(**metrics)


@app.post("/training/export", response_model=TrainingExportResponse)
def export_training_dataset() -> TrainingExportResponse:
    payload = history_repository.export_training_dataset(TRAINING_EXPORT_DIR)
    return TrainingExportResponse(**payload)


@app.get("/models/versions", response_model=ModelRegistryResponse)
def list_model_versions() -> ModelRegistryResponse:
    registry = list_versions_with_state()
    return ModelRegistryResponse(**registry)


@app.post("/models/activate", response_model=ModelRegistryResponse)
def activate_model(payload: ActivateModelRequest) -> ModelRegistryResponse:
    try:
        registry = activate_version(payload.version)
        sentiment_service.reload()
        with_state = {
            "active_version": registry.get("active_version"),
            "versions": [
                {
                    **item,
                    "is_active": item.get("version") == registry.get("active_version"),
                }
                for item in registry.get("versions", [])
            ],
        }
        return ModelRegistryResponse(**with_state)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
