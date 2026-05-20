from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from ratings.models import Rating


class RatingRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def upsert(self, user_id: int, book_id: int, score: int) -> Rating:
        stmt = (
            insert(Rating)
            .values(user_id=user_id, book_id=book_id, score=score)
            .on_conflict_do_update(
                constraint="uq_ratings_user_book",
                set_={"score": score, "updated_at": func.now()},
            )
            .returning(Rating)
        )
        result = await self.session.execute(stmt)
        await self.session.flush()
        return result.scalar_one()

    async def list_by_user(self, user_id: int) -> list[Rating]:
        result = await self.session.execute(
            select(Rating).where(Rating.user_id == user_id).order_by(Rating.created_at)
        )
        return list(result.scalars().all())
