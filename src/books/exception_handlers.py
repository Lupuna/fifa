from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from books.exceptions import BookNotFound


async def _not_found(_: Request, exc: BookNotFound) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": f"Book '{exc.identifier}' not found"},
    )


def register_books_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(BookNotFound, _not_found)
