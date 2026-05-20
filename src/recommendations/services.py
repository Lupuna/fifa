import math
from collections import defaultdict

from books.models import Book
from books.repositories import BookRepository
from config import settings
from ratings.repositories import RatingRepository
from recommendations.models import Recommendation
from recommendations.repositories import RecommendationRepository
from users.exceptions import UserNotFound
from users.repositories import UserRepository


class RecommendationReadService:
    def __init__(
        self,
        repository: RecommendationRepository,
        user_repository: UserRepository,
    ) -> None:
        self.repository = repository
        self.user_repository = user_repository

    async def list_for_user(
        self, user_id: int, limit: int | None = None
    ) -> list[tuple[Recommendation, Book]]:
        user = await self.user_repository.get_by_id(user_id)
        if user is None:
            raise UserNotFound(identifier=str(user_id))
        effective_limit = limit if limit is not None else settings.RECOMMENDATIONS_TOP_N
        return await self.repository.list_for_user(user_id, effective_limit)


class RecommendationComputeService:
    NEUTRAL_SCORE = 3

    def __init__(
        self,
        repository: RecommendationRepository,
        rating_repository: RatingRepository,
        book_repository: BookRepository,
        user_repository: UserRepository,
        top_n: int | None = None,
    ) -> None:
        self.repository = repository
        self.rating_repository = rating_repository
        self.book_repository = book_repository
        self.user_repository = user_repository
        self.top_n = top_n if top_n is not None else settings.RECOMMENDATIONS_TOP_N

    async def recompute_all(self) -> int:
        users = await self.user_repository.list_all()
        for user in users:
            await self.recompute_for_user(user.id)
        return len(users)

    async def recompute_for_user(self, user_id: int) -> None:
        ratings = await self.rating_repository.list_by_user(user_id)

        if not ratings:
            top_books = await self.book_repository.list_top_by_avg_rating(limit=self.top_n)
            items = [(b.id, 0.0, rank) for rank, b in enumerate(top_books)]
            await self.repository.replace_for_user(user_id, items)
            return

        rated_book_ids = [r.book_id for r in ratings]
        rated_books = await self.book_repository.list_by_ids_with_genres(rated_book_ids)
        rated_books_by_id = {b.id: b for b in rated_books}

        genre_weights: dict[int, float] = defaultdict(float)
        for rating in ratings:
            book = rated_books_by_id.get(rating.book_id)
            if book is None:
                continue
            delta = rating.score - self.NEUTRAL_SCORE
            for genre in book.genres:
                genre_weights[genre.id] += delta

        norm = math.sqrt(sum(w * w for w in genre_weights.values())) or 1.0
        genre_weights = {gid: w / norm for gid, w in genre_weights.items()}

        candidates = await self.book_repository.list_unread_with_genres(rated_book_ids)
        scored: list[tuple[int, float]] = []
        for book in candidates:
            score = sum(genre_weights.get(g.id, 0.0) for g in book.genres)
            scored.append((book.id, score))

        scored.sort(key=lambda x: (-x[1], x[0]))
        top = scored[: self.top_n]

        items = [(book_id, score, rank) for rank, (book_id, score) in enumerate(top)]
        await self.repository.replace_for_user(user_id, items)
