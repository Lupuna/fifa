from unittest.mock import AsyncMock

import pytest

from books.exceptions import BookNotFound
from books.models import Book
from ratings.exceptions import InvalidRatingScore
from ratings.models import Rating
from ratings.services import RatingService
from users.exceptions import UserNotFound
from users.models import User


def _make_service():
    return RatingService(
        repository=AsyncMock(),
        user_repository=AsyncMock(),
        book_repository=AsyncMock(),
    )


async def test_upsert_rating_calls_repo_with_validated_inputs():
    service = _make_service()
    service.user_repository.get_by_id.return_value = User(id=1, email="x@y", name="x")
    service.book_repository.get_by_id.return_value = Book(id=2, title="t", author="a")
    expected = Rating(user_id=1, book_id=2, score=4)
    service.repository.upsert.return_value = expected

    result = await service.upsert(user_id=1, book_id=2, score=4)

    assert result is expected
    service.repository.upsert.assert_awaited_once_with(user_id=1, book_id=2, score=4)


async def test_upsert_rating_invalid_score_raises():
    service = _make_service()
    with pytest.raises(InvalidRatingScore):
        await service.upsert(user_id=1, book_id=2, score=6)
    service.repository.upsert.assert_not_called()


async def test_upsert_rating_user_not_found_raises():
    service = _make_service()
    service.user_repository.get_by_id.return_value = None

    with pytest.raises(UserNotFound):
        await service.upsert(user_id=999, book_id=2, score=3)
    service.repository.upsert.assert_not_called()


async def test_upsert_rating_book_not_found_raises():
    service = _make_service()
    service.user_repository.get_by_id.return_value = User(email="x@y", name="x")
    service.book_repository.get_by_id.return_value = None

    with pytest.raises(BookNotFound):
        await service.upsert(user_id=1, book_id=999, score=3)
    service.repository.upsert.assert_not_called()


async def test_list_user_ratings_unknown_user_raises():
    service = _make_service()
    service.user_repository.get_by_id.return_value = None

    with pytest.raises(UserNotFound):
        await service.list_by_user(999)
