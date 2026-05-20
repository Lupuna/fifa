from fastapi import APIRouter, Depends, status

from users.deps import get_user_service
from users.schemas import UserCreate, UserRead
from users.services import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/", response_model=list[UserRead])
async def list_users(service: UserService = Depends(get_user_service)) -> list[UserRead]:
    users = await service.list_all()
    return [UserRead.model_validate(u) for u in users]


@router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: UserCreate,
    service: UserService = Depends(get_user_service),
) -> UserRead:
    user = await service.create(email=payload.email, name=payload.name)
    return UserRead.model_validate(user)


@router.get("/{user_id}", response_model=UserRead)
async def get_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
) -> UserRead:
    user = await service.get_by_id(user_id)
    return UserRead.model_validate(user)
