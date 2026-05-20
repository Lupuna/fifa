from collections.abc import Sequence

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from books.models import Book
from recommendations.models import Recommendation


class RecommendationRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_for_user(
        self, user_id: int, limit: int
    ) -> list[tuple[Recommendation, Book]]:
        stmt = (
            select(Recommendation, Book)
            .join(Book, Book.id == Recommendation.book_id)
            .where(Recommendation.user_id == user_id)
            .order_by(Recommendation.rank)
            .options(selectinload(Book.genres))
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return [(row[0], row[1]) for row in result.all()]

    async def replace_for_user(
        self,
        user_id: int,
        items: Sequence[tuple[int, float, int]],
    ) -> None:
        await self.session.execute(
            delete(Recommendation).where(Recommendation.user_id == user_id)
        )
        if items:
            self.session.add_all(
                [
                    Recommendation(user_id=user_id, book_id=book_id, score=score, rank=rank)
                    for book_id, score, rank in items
                ]
            )
        await self.session.flush()
