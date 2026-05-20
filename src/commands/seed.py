import asyncio
import logging

from slugify import slugify
from sqlalchemy import select

from books.models import Book
from books.repositories import BookRepository
from genres.models import Genre
from genres.repositories import GenreRepository
from infrastructure.database import async_session_maker
from infrastructure.logging import configure_logging
from ratings.repositories import RatingRepository
from recommendations.repositories import RecommendationRepository
from recommendations.services import RecommendationComputeService
from users.models import User
from users.repositories import UserRepository

logger = logging.getLogger("seed")


GENRES = ["Fantasy", "Sci-Fi", "Detective", "Romance", "Non-fiction"]

BOOKS = [
    ("The Name of the Wind", "Patrick Rothfuss", ["Fantasy"], 2007),
    ("Mistborn", "Brandon Sanderson", ["Fantasy"], 2006),
    ("The Way of Kings", "Brandon Sanderson", ["Fantasy"], 2010),
    ("A Game of Thrones", "George R.R. Martin", ["Fantasy"], 1996),
    ("Dune", "Frank Herbert", ["Sci-Fi"], 1965),
    ("Foundation", "Isaac Asimov", ["Sci-Fi"], 1951),
    ("Hyperion", "Dan Simmons", ["Sci-Fi"], 1989),
    ("Project Hail Mary", "Andy Weir", ["Sci-Fi"], 2021),
    ("The Big Sleep", "Raymond Chandler", ["Detective"], 1939),
    ("Murder on the Orient Express", "Agatha Christie", ["Detective"], 1934),
    ("The Girl with the Dragon Tattoo", "Stieg Larsson", ["Detective"], 2005),
    ("Gone Girl", "Gillian Flynn", ["Detective"], 2012),
    ("Pride and Prejudice", "Jane Austen", ["Romance"], 1813),
    ("Outlander", "Diana Gabaldon", ["Romance"], 1991),
    ("Me Before You", "Jojo Moyes", ["Romance"], 2012),
    ("The Notebook", "Nicholas Sparks", ["Romance"], 1996),
    ("Sapiens", "Yuval Noah Harari", ["Non-fiction"], 2011),
    ("Educated", "Tara Westover", ["Non-fiction"], 2018),
    ("Atomic Habits", "James Clear", ["Non-fiction"], 2018),
    ("The Martian Chronicles", "Ray Bradbury", ["Sci-Fi", "Fantasy"], 1950),
]

USERS_WITH_RATINGS = [
    (
        "alice@example.com",
        "Alice",
        [
            ("The Name of the Wind", 5),
            ("Mistborn", 5),
            ("The Way of Kings", 4),
            ("A Game of Thrones", 4),
            ("Dune", 2),
        ],
    ),
    (
        "bob@example.com",
        "Bob",
        [
            ("Dune", 5),
            ("Foundation", 5),
            ("Hyperion", 4),
            ("Murder on the Orient Express", 5),
        ],
    ),
    (
        "charlie@example.com",
        "Charlie",
        [],
    ),
]


async def _ensure_genre(repo: GenreRepository, name: str) -> Genre:
    slug = slugify(name)
    existing = await repo.get_by_slug(slug)
    if existing:
        return existing
    return await repo.create(name=name, slug=slug)


async def _ensure_book(
    session, repo: BookRepository, title: str, author: str, genres: list[Genre], year: int
) -> Book:
    result = await session.execute(
        select(Book).where(Book.title == title, Book.author == author)
    )
    existing = result.scalar_one_or_none()
    if existing:
        return existing
    return await repo.create(
        title=title,
        author=author,
        description=None,
        published_year=year,
        genres=genres,
    )


async def _ensure_user(repo: UserRepository, email: str, name: str) -> User:
    existing = await repo.get_by_email(email)
    if existing:
        return existing
    return await repo.create(email=email, name=name)


async def seed() -> None:
    async with async_session_maker() as session:
        genre_repo = GenreRepository(session)
        book_repo = BookRepository(session)
        user_repo = UserRepository(session)
        rating_repo = RatingRepository(session)
        rec_repo = RecommendationRepository(session)

        logger.info("Creating genres...")
        genre_by_name: dict[str, Genre] = {}
        for genre_name in GENRES:
            genre_by_name[genre_name] = await _ensure_genre(genre_repo, genre_name)

        logger.info("Creating books...")
        book_by_title: dict[str, Book] = {}
        for title, author, genre_names, year in BOOKS:
            genres = [genre_by_name[g] for g in genre_names]
            book = await _ensure_book(session, book_repo, title, author, genres, year)
            book_by_title[title] = book

        logger.info("Creating users and ratings...")
        for email, name, rating_items in USERS_WITH_RATINGS:
            user = await _ensure_user(user_repo, email, name)
            for book_title, score in rating_items:
                await rating_repo.upsert(
                    user_id=user.id, book_id=book_by_title[book_title].id, score=score
                )

        await session.commit()
        logger.info("Seed data committed.")

        logger.info("Computing initial recommendations for all users...")
        compute = RecommendationComputeService(
            repository=rec_repo,
            rating_repository=rating_repo,
            book_repository=book_repo,
            user_repository=user_repo,
        )
        processed = await compute.recompute_all()
        await session.commit()
        logger.info("Recommendations computed for %s users.", processed)


def main() -> None:
    configure_logging()
    asyncio.run(seed())


if __name__ == "__main__":
    main()
