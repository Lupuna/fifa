from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from genres.repositories import GenreRepository
from genres.services import GenreService
from infrastructure.database import get_db


def get_genre_repository(session: AsyncSession = Depends(get_db)) -> GenreRepository:
    return GenreRepository(session)


def get_genre_service(
    repository: GenreRepository = Depends(get_genre_repository),
) -> GenreService:
    return GenreService(repository)
