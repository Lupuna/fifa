from fastapi import APIRouter, Depends, status

from genres.deps import get_genre_service
from genres.schemas import GenreCreate, GenreRead
from genres.services import GenreService

router = APIRouter(prefix="/genres", tags=["genres"])


@router.get("/", response_model=list[GenreRead])
async def list_genres(service: GenreService = Depends(get_genre_service)) -> list[GenreRead]:
    genres = await service.list_all()
    return [GenreRead.model_validate(g) for g in genres]


@router.post("/", response_model=GenreRead, status_code=status.HTTP_201_CREATED)
async def create_genre(
    payload: GenreCreate,
    service: GenreService = Depends(get_genre_service),
) -> GenreRead:
    genre = await service.create(payload.name)
    return GenreRead.model_validate(genre)
