from books.exceptions import BookNotFound
from books.models import Book
from books.repositories import BookRepository
from genres.exceptions import GenreNotFound
from genres.repositories import GenreRepository


class BookService:
    def __init__(self, repository: BookRepository, genre_repository: GenreRepository) -> None:
        self.repository = repository
        self.genre_repository = genre_repository

    async def create(
        self,
        title: str,
        author: str,
        description: str | None,
        published_year: int | None,
        genre_ids: list[int],
    ) -> Book:
        genres = await self.genre_repository.get_by_ids(genre_ids)
        found_ids = {g.id for g in genres}
        missing = [gid for gid in genre_ids if gid not in found_ids]
        if missing:
            raise GenreNotFound(identifier=missing[0])
        return await self.repository.create(
            title=title,
            author=author,
            description=description,
            published_year=published_year,
            genres=genres,
        )

    async def get_by_id(self, book_id: int) -> Book:
        book = await self.repository.get_by_id(book_id)
        if book is None:
            raise BookNotFound(identifier=str(book_id))
        return book

    async def list_books(
        self,
        genre_id: int | None,
        author: str | None,
        limit: int,
        offset: int,
    ) -> list[Book]:
        return await self.repository.list_books(
            genre_id=genre_id, author=author, limit=limit, offset=offset
        )

    async def delete(self, book_id: int) -> None:
        affected = await self.repository.delete(book_id)
        if affected == 0:
            raise BookNotFound(identifier=str(book_id))
