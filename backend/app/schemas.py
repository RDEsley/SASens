from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


SentimentLabel = Literal["positivo", "negativo", "neutro"]
FeedbackVote = Literal["like", "dislike"]


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000)

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Texto nao pode ser vazio.")
        return normalized


class AnalyzeResponse(BaseModel):
    id: int
    text: str
    label: SentimentLabel
    score: float = Field(..., ge=0.0, le=1.0)
    explanation: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class HistoryResponse(BaseModel):
    items: list[AnalyzeResponse]


class TrendPoint(BaseModel):
    date: str
    positivo: int = 0
    negativo: int = 0
    neutro: int = 0
    total: int = 0


class TrendsResponse(BaseModel):
    days: int
    points: list[TrendPoint]


class FeedbackRequest(BaseModel):
    analysis_id: int = Field(..., gt=0)
    vote: FeedbackVote
    corrected_label: SentimentLabel | None = None


class FeedbackResponse(BaseModel):
    id: int
    analysis_id: int
    vote: FeedbackVote
    corrected_label: SentimentLabel | None = None
    created_at: datetime
    updated_at: datetime


class FeedbackClassMetrics(BaseModel):
    label: SentimentLabel
    total_feedbacks: int
    likes: int
    dislikes: int
    like_rate: float = Field(..., ge=0.0, le=100.0)


class FeedbackMetricsResponse(BaseModel):
    total_feedbacks: int
    likes: int
    dislikes: int
    like_rate: float = Field(..., ge=0.0, le=100.0)
    by_label: list[FeedbackClassMetrics]


class TrainingExportResponse(BaseModel):
    file_path: str
    total_samples: int
    from_likes: int
    from_corrected_labels: int


class ModelVersionInfo(BaseModel):
    version: str
    path: str
    metrics: dict
    created_at: str
    is_active: bool


class ModelRegistryResponse(BaseModel):
    active_version: str | None
    versions: list[ModelVersionInfo]


class ActivateModelRequest(BaseModel):
    version: str = Field(..., min_length=1)
