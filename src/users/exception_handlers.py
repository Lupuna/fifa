from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from users.exceptions import UserAlreadyExists, UserNotFound


async def _already_exists(_: Request, exc: UserAlreadyExists) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": f"User '{exc.identifier}' already exists"},
    )


async def _not_found(_: Request, exc: UserNotFound) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": f"User '{exc.identifier}' not found"},
    )


def register_users_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(UserAlreadyExists, _already_exists)
    app.add_exception_handler(UserNotFound, _not_found)
