from users.exceptions import UserAlreadyExists, UserNotFound
from users.models import User
from users.repositories import UserRepository


class UserService:
    def __init__(self, repository: UserRepository) -> None:
        self.repository = repository

    async def create(self, email: str, name: str) -> User:
        existing = await self.repository.get_by_email(email)
        if existing is not None:
            raise UserAlreadyExists(identifier=email)
        return await self.repository.create(email=email, name=name)

    async def get_by_id(self, user_id: int) -> User:
        user = await self.repository.get_by_id(user_id)
        if user is None:
            raise UserNotFound(identifier=str(user_id))
        return user

    async def list_all(self) -> list[User]:
        return await self.repository.list_all()
