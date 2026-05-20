from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from genres.models import Genre


class GenreRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, name: str, slug: str) -> Genre:
        genre = Genre(name=name, slug=slug)
        self.session.add(genre)
        await self.session.flush()
        return genre

    async def get_by_id(self, genre_id: int) -> Genre | None:
        return await self.session.get(Genre, genre_id)

    async def get_by_slug(self, slug: str) -> Genre | None:
        result = await self.session.execute(select(Genre).where(Genre.slug == slug))
        return result.scalar_one_or_none()

    async def get_by_ids(self, ids: Sequence[int]) -> list[Genre]:
        if not ids:
            return []
        result = await self.session.execute(select(Genre).where(Genre.id.in_(ids)))
        return list(result.scalars().all())

    async def list_all(self) -> list[Genre]:
        result = await self.session.execute(select(Genre).order_by(Genre.id))
        return list(result.scalars().all())
