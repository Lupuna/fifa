from collections.abc import Iterable

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from books.models import Book
from genres.models import Genre
from ratings.models import Rating


class BookRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        title: str,
        author: str,
        description: str | None,
        published_year: int | None,
        genres: list[Genre],
    ) -> Book:
        book = Book(
            title=title,
            author=author,
            description=description,
            published_year=published_year,
            genres=genres,
        )
        self.session.add(book)
        await self.session.flush()
        await self.session.refresh(book, attribute_names=["genres"])
        return book

    async def get_by_id(self, book_id: int) -> Book | None:
        result = await self.session.execute(
            select(Book).where(Book.id == book_id).options(selectinload(Book.genres))
        )
        return result.scalar_one_or_none()

    async def list_books(
        self,
        genre_id: int | None = None,
        author: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Book]:
        stmt = select(Book).options(selectinload(Book.genres))
        if author is not None:
            stmt = stmt.where(Book.author == author)
        if genre_id is not None:
            stmt = stmt.where(Book.genres.any(Genre.id == genre_id))
        stmt = stmt.order_by(Book.title).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return list(result.scalars().unique().all())

    async def delete(self, book_id: int) -> int:
        result = await self.session.execute(delete(Book).where(Book.id == book_id))
        return result.rowcount or 0

    async def list_top_by_avg_rating(self, limit: int) -> list[Book]:
        stmt = (
            select(Book, func.coalesce(func.avg(Rating.score), 0).label("avg_score"))
            .outerjoin(Rating, Rating.book_id == Book.id)
            .group_by(Book.id)
            .order_by(func.coalesce(func.avg(Rating.score), 0).desc(), Book.title)
            .options(selectinload(Book.genres))
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return [row[0] for row in result.all()]

    async def list_unread_with_genres(self, rated_book_ids: Iterable[int]) -> list[Book]:
        excluded = list(rated_book_ids)
        stmt = select(Book).options(selectinload(Book.genres))
        if excluded:
            stmt = stmt.where(Book.id.notin_(excluded))
        result = await self.session.execute(stmt)
        return list(result.scalars().unique().all())

    async def list_by_ids_with_genres(self, ids: Iterable[int]) -> list[Book]:
        ids_list = list(ids)
        if not ids_list:
            return []
        stmt = (
            select(Book)
            .where(Book.id.in_(ids_list))
            .options(selectinload(Book.genres))
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().unique().all())
