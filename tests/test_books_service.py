from unittest.mock import AsyncMock

import pytest

from books.exceptions import BookNotFound
from books.models import Book
from books.services import BookService
from genres.exceptions import GenreNotFound
from genres.models import Genre


async def test_create_book_success():
    book_repo = AsyncMock()
    genre_repo = AsyncMock()
    genre_repo.get_by_ids.return_value = [Genre(id=1, name="Fantasy", slug="fantasy")]
    created = Book(title="t", author="a")
    book_repo.create.return_value = created

    service = BookService(book_repo, genre_repo)
    result = await service.create(
        title="t",
        author="a",
        description=None,
        published_year=None,
        genre_ids=[1],
    )

    assert result is created
    book_repo.create.assert_awaited_once()
    args = book_repo.create.await_args.kwargs
    assert args["title"] == "t"
    assert len(args["genres"]) == 1


async def test_create_book_unknown_genre_raises():
    book_repo = AsyncMock()
    genre_repo = AsyncMock()
    genre_repo.get_by_ids.return_value = [Genre(id=1, name="Fantasy", slug="fantasy")]

    service = BookService(book_repo, genre_repo)
    with pytest.raises(GenreNotFound):
        await service.create(
            title="t",
            author="a",
            description=None,
            published_year=None,
            genre_ids=[1, 999],
        )

    book_repo.create.assert_not_called()


async def test_list_books_proxies_filters_to_repo():
    book_repo = AsyncMock()
    genre_repo = AsyncMock()
    book_repo.list_books.return_value = []

    service = BookService(book_repo, genre_repo)
    await service.list_books(genre_id=5, author="x", limit=10, offset=20)

    book_repo.list_books.assert_awaited_once_with(genre_id=5, author="x", limit=10, offset=20)


async def test_delete_book_not_found_raises():
    book_repo = AsyncMock()
    genre_repo = AsyncMock()
    book_repo.delete.return_value = 0

    service = BookService(book_repo, genre_repo)
    with pytest.raises(BookNotFound):
        await service.delete(999)


async def test_get_book_not_found_raises():
    book_repo = AsyncMock()
    genre_repo = AsyncMock()
    book_repo.get_by_id.return_value = None

    service = BookService(book_repo, genre_repo)
    with pytest.raises(BookNotFound):
        await service.get_by_id(999)
