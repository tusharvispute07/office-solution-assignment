from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from datetime import datetime

from app.db.database import get_db
from app.schemas.user import UserCreate, UserResponse, UserUpdate, UserStatsResponse
from app.services.user_service import UserService

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(
    user: UserCreate,
    db: AsyncSession = Depends(get_db),
):
    return await UserService.create_user(db, user)


@router.get(
    "",
    response_model=list[UserResponse],
)
async def get_users(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await UserService.get_users(
        db=db,
        skip=skip,
        limit=limit,
    )

@router.get(
    "/search",
    response_model=list[UserResponse],
)
async def search_users(
    name: str | None = None,
    created_after: datetime | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await UserService.search_users(
        db=db,
        name=name,
        created_after=created_after,
        skip=skip,
        limit=limit,
    )

@router.get(
    "/stats",
    response_model=UserStatsResponse,
)
async def get_user_stats(
    db: AsyncSession = Depends(get_db),
):
    return await UserService.get_user_stats(db)

@router.get(
    "/{user_id}",
    response_model=UserResponse,
)
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
):
    user = await UserService.get_user_by_id(
        db=db,
        user_id=user_id,
    )

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    return user


@router.put(
    "/{user_id}",
    response_model=UserResponse,
)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: AsyncSession = Depends(get_db),
):
    user = await UserService.get_user_by_id(
        db=db,
        user_id=user_id,
    )

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    return await UserService.update_user(
        db=db,
        user=user,
        user_data=user_data,
    )


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
):
    user = await UserService.get_user_by_id(
        db=db,
        user_id=user_id,
    )

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    await UserService.delete_user(
        db=db,
        user=user,
    )

    return None