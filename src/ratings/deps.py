from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from books.deps import get_book_repository
from books.repositories import BookRepository
from infrastructure.database import get_db
from ratings.repositories import RatingRepository
from ratings.services import RatingService
from users.deps import get_user_repository
from users.repositories import UserRepository


def get_rating_repository(session: AsyncSession = Depends(get_db)) -> RatingRepository:
    return RatingRepository(session)


def get_rating_service(
    repository: RatingRepository = Depends(get_rating_repository),
    user_repository: UserRepository = Depends(get_user_repository),
    book_repository: BookRepository = Depends(get_book_repository),
) -> RatingService:
    return RatingService(
        repository=repository,
        user_repository=user_repository,
        book_repository=book_repository,
    )
