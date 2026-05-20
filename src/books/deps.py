from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from books.repositories import BookRepository
from books.services import BookService
from genres.deps import get_genre_repository
from genres.repositories import GenreRepository
from infrastructure.database import get_db


def get_book_repository(session: AsyncSession = Depends(get_db)) -> BookRepository:
    return BookRepository(session)


def get_book_service(
    repository: BookRepository = Depends(get_book_repository),
    genre_repository: GenreRepository = Depends(get_genre_repository),
) -> BookService:
    return BookService(repository=repository, genre_repository=genre_repository)
