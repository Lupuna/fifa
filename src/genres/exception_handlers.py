from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from genres.exceptions import GenreAlreadyExists, GenreNotFound


async def _already_exists(_: Request, exc: GenreAlreadyExists) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": f"Genre '{exc.identifier}' already exists"},
    )


async def _not_found(_: Request, exc: GenreNotFound) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": f"Genre '{exc.identifier}' not found"},
    )


def register_genres_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(GenreAlreadyExists, _already_exists)
    app.add_exception_handler(GenreNotFound, _not_found)
