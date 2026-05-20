from fastapi import APIRouter, Depends, status

from ratings.deps import get_rating_service
from ratings.schemas import RatingRead, RatingUpsert
from ratings.services import RatingService

router = APIRouter(prefix="/ratings", tags=["ratings"])


@router.post("/", response_model=RatingRead, status_code=status.HTTP_200_OK)
async def upsert_rating(
    payload: RatingUpsert,
    service: RatingService = Depends(get_rating_service),
) -> RatingRead:
    rating = await service.upsert(
        user_id=payload.user_id, book_id=payload.book_id, score=payload.score
    )
    return RatingRead.model_validate(rating)


@router.get("/user/{user_id}", response_model=list[RatingRead])
async def list_user_ratings(
    user_id: int,
    service: RatingService = Depends(get_rating_service),
) -> list[RatingRead]:
    ratings = await service.list_by_user(user_id)
    return [RatingRead.model_validate(r) for r in ratings]
