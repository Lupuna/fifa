from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from genres.schemas import GenreRead


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    author: str = Field(min_length=1, max_length=255)
    description: str | None = None
    published_year: int | None = Field(default=None, ge=1, le=3000)
    genre_ids: list[int] = Field(default_factory=list)


class BookRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    description: str | None
    published_year: int | None
    created_at: datetime
    genres: list[GenreRead]
