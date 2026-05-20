from fastapi import APIRouter, Depends, Query, status

from books.schemas import BookRead
from recommendations.deps import get_recommendation_read_service
from recommendations.schemas import RecommendationRead, RecomputeResponse
from recommendations.services import RecommendationReadService
from recommendations.tasks import recompute_for_user_task

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("/{user_id}", response_model=list[RecommendationRead])
async def get_user_recommendations(
    user_id: int,
    limit: int | None = Query(default=None, ge=1, le=100),
    service: RecommendationReadService = Depends(get_recommendation_read_service),
) -> list[RecommendationRead]:
    pairs = await service.list_for_user(user_id, limit=limit)
    return [
        RecommendationRead(
            rank=rec.rank,
            score=rec.score,
            computed_at=rec.computed_at,
            book=BookRead.model_validate(book),
        )
        for rec, book in pairs
    ]


@router.post(
    "/{user_id}/recompute",
    response_model=RecomputeResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def trigger_recompute(user_id: int) -> RecomputeResponse:
    async_result = recompute_for_user_task.delay(user_id)
    return RecomputeResponse(status="queued", task_id=async_result.id)
