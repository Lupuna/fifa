from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RatingUpsert(BaseModel):
    user_id: int
    book_id: int
    score: int = Field(ge=1, le=5)


class RatingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    book_id: int
    score: int
    created_at: datetime
    updated_at: datetime
