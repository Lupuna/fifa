from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from books.deps import get_book_repository
from books.repositories import BookRepository
from infrastructure.database import get_db
from ratings.deps import get_rating_repository
from ratings.repositories import RatingRepository
from recommendations.repositories import RecommendationRepository
from recommendations.services import RecommendationComputeService, RecommendationReadService
from users.deps import get_user_repository
from users.repositories import UserRepository


def get_recommendation_repository(
    session: AsyncSession = Depends(get_db),
) -> RecommendationRepository:
    return RecommendationRepository(session)


def get_recommendation_read_service(
    repository: RecommendationRepository = Depends(get_recommendation_repository),
    user_repository: UserRepository = Depends(get_user_repository),
) -> RecommendationReadService:
    return RecommendationReadService(repository=repository, user_repository=user_repository)


def get_recommendation_compute_service(
    repository: RecommendationRepository = Depends(get_recommendation_repository),
    rating_repository: RatingRepository = Depends(get_rating_repository),
    book_repository: BookRepository = Depends(get_book_repository),
    user_repository: UserRepository = Depends(get_user_repository),
) -> RecommendationComputeService:
    return RecommendationComputeService(
        repository=repository,
        rating_repository=rating_repository,
        book_repository=book_repository,
        user_repository=user_repository,
    )
