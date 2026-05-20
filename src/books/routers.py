from fastapi import APIRouter, Depends, Query, status

from books.deps import get_book_service
from books.schemas import BookCreate, BookRead
from books.services import BookService

router = APIRouter(prefix="/books", tags=["books"])


@router.get("/", response_model=list[BookRead])
async def list_books(
    genre_id: int | None = Query(default=None),
    author: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    service: BookService = Depends(get_book_service),
) -> list[BookRead]:
    books = await service.list_books(genre_id=genre_id, author=author, limit=limit, offset=offset)
    return [BookRead.model_validate(b) for b in books]


@router.post("/", response_model=BookRead, status_code=status.HTTP_201_CREATED)
async def create_book(
    payload: BookCreate,
    service: BookService = Depends(get_book_service),
) -> BookRead:
    book = await service.create(
        title=payload.title,
        author=payload.author,
        description=payload.description,
        published_year=payload.published_year,
        genre_ids=payload.genre_ids,
    )
    return BookRead.model_validate(book)


@router.get("/{book_id}", response_model=BookRead)
async def get_book(
    book_id: int,
    service: BookService = Depends(get_book_service),
) -> BookRead:
    book = await service.get_by_id(book_id)
    return BookRead.model_validate(book)


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(
    book_id: int,
    service: BookService = Depends(get_book_service),
) -> None:
    await service.delete(book_id)
