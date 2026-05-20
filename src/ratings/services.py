from books.exceptions import BookNotFound
from books.repositories import BookRepository
from ratings.exceptions import InvalidRatingScore
from ratings.models import Rating
from ratings.repositories import RatingRepository
from users.exceptions import UserNotFound
from users.repositories import UserRepository


class RatingService:
    MIN_SCORE = 1
    MAX_SCORE = 5

    def __init__(
        self,
        repository: RatingRepository,
        user_repository: UserRepository,
        book_repository: BookRepository,
    ) -> None:
        self.repository = repository
        self.user_repository = user_repository
        self.book_repository = book_repository

    async def upsert(self, user_id: int, book_id: int, score: int) -> Rating:
        if not (self.MIN_SCORE <= score <= self.MAX_SCORE):
            raise InvalidRatingScore(identifier=score)

        user = await self.user_repository.get_by_id(user_id)
        if user is None:
            raise UserNotFound(identifier=str(user_id))

        book = await self.book_repository.get_by_id(book_id)
        if book is None:
            raise BookNotFound(identifier=str(book_id))

        return await self.repository.upsert(user_id=user_id, book_id=book_id, score=score)

    async def list_by_user(self, user_id: int) -> list[Rating]:
        user = await self.user_repository.get_by_id(user_id)
        if user is None:
            raise UserNotFound(identifier=str(user_id))
        return await self.repository.list_by_user(user_id)
