from slugify import slugify

from genres.exceptions import GenreAlreadyExists
from genres.models import Genre
from genres.repositories import GenreRepository


class GenreService:
    def __init__(self, repository: GenreRepository) -> None:
        self.repository = repository

    async def create(self, name: str) -> Genre:
        slug = slugify(name)
        existing = await self.repository.get_by_slug(slug)
        if existing is not None:
            raise GenreAlreadyExists(identifier=slug)
        return await self.repository.create(name=name, slug=slug)

    async def list_all(self) -> list[Genre]:
        return await self.repository.list_all()
