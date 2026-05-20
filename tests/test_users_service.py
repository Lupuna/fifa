from unittest.mock import AsyncMock

import pytest

from users.exceptions import UserAlreadyExists, UserNotFound
from users.models import User
from users.services import UserService


async def test_create_user_success():
    repo = AsyncMock()
    repo.get_by_email.return_value = None
    expected = User(email="a@b.com", name="A")
    repo.create.return_value = expected

    service = UserService(repo)
    result = await service.create(email="a@b.com", name="A")

    assert result is expected
    repo.create.assert_awaited_once_with(email="a@b.com", name="A")


async def test_create_user_duplicate_email_raises():
    repo = AsyncMock()
    repo.get_by_email.return_value = User(email="a@b.com", name="A")

    service = UserService(repo)
    with pytest.raises(UserAlreadyExists):
        await service.create(email="a@b.com", name="A")

    repo.create.assert_not_called()


async def test_get_user_not_found_raises():
    repo = AsyncMock()
    repo.get_by_id.return_value = None

    service = UserService(repo)
    with pytest.raises(UserNotFound):
        await service.get_by_id(999)
