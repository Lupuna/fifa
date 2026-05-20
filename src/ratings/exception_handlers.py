from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from ratings.exceptions import InvalidRatingScore


async def _invalid_score(_: Request, exc: InvalidRatingScore) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": f"Rating score '{exc.identifier}' must be between 1 and 5"},
    )


def register_ratings_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(InvalidRatingScore, _invalid_score)
