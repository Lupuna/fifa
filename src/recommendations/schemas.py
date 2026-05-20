from datetime import datetime

from pydantic import BaseModel, ConfigDict

from books.schemas import BookRead


class RecommendationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    rank: int
    score: float
    computed_at: datetime
    book: BookRead


class RecomputeResponse(BaseModel):
    status: str
    task_id: str
