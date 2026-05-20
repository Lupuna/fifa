from unittest.mock import AsyncMock

import pytest

from books.models import Book
from genres.models import Genre
from ratings.models import Rating
from recommendations.services import RecommendationComputeService, RecommendationReadService
from users.exceptions import UserNotFound
from users.models import User


def _build_service(top_n: int = 10) -> RecommendationComputeService:
    return RecommendationComputeService(
        repository=AsyncMock(),
        rating_repository=AsyncMock(),
        book_repository=AsyncMock(),
        user_repository=AsyncMock(),
        top_n=top_n,
    )


async def test_recompute_for_user_cold_start_uses_top_by_avg():
    service = _build_service(top_n=3)
    user_id = 1
    service.rating_repository.list_by_user.return_value = []
    top = [
        Book(id=10, title="t1", author="a"),
        Book(id=11, title="t2", author="a"),
        Book(id=12, title="t3", author="a"),
    ]
    service.book_repository.list_top_by_avg_rating.return_value = top

    await service.recompute_for_user(user_id)

    service.book_repository.list_top_by_avg_rating.assert_awaited_once_with(limit=3)
    service.repository.replace_for_user.assert_awaited_once()
    saved_user_id, items = service.repository.replace_for_user.await_args.args
    assert saved_user_id == user_id
    assert [item[0] for item in items] == [b.id for b in top]
    assert all(item[1] == 0.0 for item in items)
    assert [item[2] for item in items] == [0, 1, 2]


async def test_recompute_for_user_golden_path_prefers_loved_genre():
    service = _build_service(top_n=5)
    user_id = 1
    fantasy = Genre(id=1, name="Fantasy", slug="fantasy")
    scifi = Genre(id=2, name="Sci-Fi", slug="sci-fi")

    service.rating_repository.list_by_user.return_value = [
        Rating(user_id=user_id, book_id=100, score=5),
    ]
    service.book_repository.list_by_ids_with_genres.return_value = [
        Book(id=100, title="rated", author="a", genres=[fantasy]),
    ]
    fantasy_book = Book(id=200, title="fantasy-cand", author="a", genres=[fantasy])
    scifi_book = Book(id=201, title="scifi-cand", author="a", genres=[scifi])
    service.book_repository.list_unread_with_genres.return_value = [scifi_book, fantasy_book]

    await service.recompute_for_user(user_id)

    items = service.repository.replace_for_user.await_args.args[1]
    assert items[0][0] == fantasy_book.id, "fantasy-кандидат должен быть первым"
    assert items[0][1] > 0
    assert items[1][0] == scifi_book.id
    assert items[1][1] == 0.0


async def test_recompute_for_user_excludes_rated_books():
    service = _build_service()
    user_id = 1
    fantasy = Genre(id=1, name="Fantasy", slug="fantasy")
    rated_id = 100

    service.rating_repository.list_by_user.return_value = [
        Rating(user_id=user_id, book_id=rated_id, score=4),
    ]
    service.book_repository.list_by_ids_with_genres.return_value = [
        Book(id=rated_id, title="rated", author="a", genres=[fantasy]),
    ]
    service.book_repository.list_unread_with_genres.return_value = []

    await service.recompute_for_user(user_id)

    service.book_repository.list_unread_with_genres.assert_awaited_once()
    passed_excluded = service.book_repository.list_unread_with_genres.await_args.args[0]
    assert rated_id in passed_excluded


async def test_recompute_for_user_zero_norm_safe():
    service = _build_service()
    user_id = 1
    fantasy = Genre(id=1, name="Fantasy", slug="fantasy")
    rated_id = 100

    service.rating_repository.list_by_user.return_value = [
        Rating(user_id=user_id, book_id=rated_id, score=3),
    ]
    service.book_repository.list_by_ids_with_genres.return_value = [
        Book(id=rated_id, title="rated", author="a", genres=[fantasy]),
    ]
    candidate = Book(id=200, title="c", author="a", genres=[fantasy])
    service.book_repository.list_unread_with_genres.return_value = [candidate]

    await service.recompute_for_user(user_id)

    items = service.repository.replace_for_user.await_args.args[1]
    assert len(items) == 1
    assert items[0][1] == pytest.approx(0.0)


async def test_recompute_for_user_respects_top_n():
    service = _build_service(top_n=2)
    user_id = 1
    fantasy = Genre(id=1, name="Fantasy", slug="fantasy")
    rated_id = 100

    service.rating_repository.list_by_user.return_value = [
        Rating(user_id=user_id, book_id=rated_id, score=5),
    ]
    service.book_repository.list_by_ids_with_genres.return_value = [
        Book(id=rated_id, title="r", author="a", genres=[fantasy]),
    ]
    service.book_repository.list_unread_with_genres.return_value = [
        Book(id=200 + i, title=f"b{i}", author="a", genres=[fantasy]) for i in range(5)
    ]

    await service.recompute_for_user(user_id)

    items = service.repository.replace_for_user.await_args.args[1]
    assert len(items) == 2


async def test_recompute_all_iterates_each_user():
    service = _build_service()
    user_ids = [1, 2, 3]
    service.user_repository.list_all.return_value = [
        User(id=uid, email=f"{uid}@x", name="u") for uid in user_ids
    ]
    service.rating_repository.list_by_user.return_value = []
    service.book_repository.list_top_by_avg_rating.return_value = []

    processed = await service.recompute_all()

    assert processed == 3
    assert service.rating_repository.list_by_user.await_count == 3
    called_user_ids = [
        call.args[0] for call in service.repository.replace_for_user.await_args_list
    ]
    assert called_user_ids == user_ids


async def test_read_service_unknown_user_raises():
    rec_repo = AsyncMock()
    user_repo = AsyncMock()
    user_repo.get_by_id.return_value = None

    service = RecommendationReadService(rec_repo, user_repo)
    with pytest.raises(UserNotFound):
        await service.list_for_user(999)

    rec_repo.list_for_user.assert_not_called()


async def test_read_service_proxies_to_repo():
    rec_repo = AsyncMock()
    user_repo = AsyncMock()
    user_repo.get_by_id.return_value = User(id=1, email="x", name="x")
    rec_repo.list_for_user.return_value = []

    service = RecommendationReadService(rec_repo, user_repo)
    await service.list_for_user(1, limit=7)

    rec_repo.list_for_user.assert_awaited_once_with(1, 7)
