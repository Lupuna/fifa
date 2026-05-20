from unittest.mock import AsyncMock

import pytest

from genres.exceptions import GenreAlreadyExists
from genres.models import Genre
from genres.services import GenreService


async def test_create_genre_success():
    repo = AsyncMock()
    repo.get_by_slug.return_value = None
    repo.create.return_value = Genre(id=1, name="Fantasy", slug="fantasy")

    service = GenreService(repo)
    result = await service.create("Fantasy")

    assert result.id == 1
    assert result.slug == "fantasy"
    repo.get_by_slug.assert_awaited_once_with("fantasy")
    repo.create.assert_awaited_once_with(name="Fantasy", slug="fantasy")


async def test_create_genre_already_exists_raises():
    repo = AsyncMock()
    repo.get_by_slug.return_value = Genre(id=1, name="Fantasy", slug="fantasy")

    service = GenreService(repo)
    with pytest.raises(GenreAlreadyExists):
        await service.create("Fantasy")

    repo.create.assert_not_called()


async def test_list_genres_proxies_to_repo():
    repo = AsyncMock()
    repo.list_all.return_value = [Genre(id=1, name="A", slug="a")]

    service = GenreService(repo)
    result = await service.list_all()

    assert len(result) == 1
    repo.list_all.assert_awaited_once()
