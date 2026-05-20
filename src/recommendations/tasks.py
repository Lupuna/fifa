import asyncio
import logging

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from books.repositories import BookRepository
from config import settings
from infrastructure.celery_app import celery_app
from ratings.repositories import RatingRepository
from recommendations.repositories import RecommendationRepository
from recommendations.services import RecommendationComputeService
from users.repositories import UserRepository

logger = logging.getLogger(__name__)


def _build_session_maker():
    engine = create_async_engine(settings.DATABASE_URL, poolclass=NullPool, future=True)
    return async_sessionmaker(engine, expire_on_commit=False), engine


def _build_compute_service(session) -> RecommendationComputeService:
    return RecommendationComputeService(
        repository=RecommendationRepository(session),
        rating_repository=RatingRepository(session),
        book_repository=BookRepository(session),
        user_repository=UserRepository(session),
    )


async def _recompute_all() -> int:
    sm, engine = _build_session_maker()
    try:
        async with sm() as session:
            service = _build_compute_service(session)
            count = await service.recompute_all()
            await session.commit()
            return count
    finally:
        await engine.dispose()


async def _recompute_for_user(user_id: int) -> None:
    sm, engine = _build_session_maker()
    try:
        async with sm() as session:
            service = _build_compute_service(session)
            await service.recompute_for_user(user_id)
            await session.commit()
    finally:
        await engine.dispose()


@celery_app.task(name="recommendations.recompute_all")
def recompute_all_task() -> int:
    logger.info("Starting batch recompute for all users")
    count = asyncio.run(_recompute_all())
    logger.info("Recompute finished, processed %s users", count)
    return count


@celery_app.task(name="recommendations.recompute_for_user")
def recompute_for_user_task(user_id: int) -> int:
    logger.info("Recomputing recommendations for user %s", user_id)
    asyncio.run(_recompute_for_user(user_id))
    return user_id
