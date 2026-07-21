from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.schemas.post import PostCreate, PostResponse
from app.services.post_service import PostService

router = APIRouter(
    prefix="/posts",
    tags=["Posts"],
)


@router.post(
    "",
    response_model=PostResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_post(
    post: PostCreate,
    db: AsyncSession = Depends(get_db),
):

    created = await PostService.create_post(
        db,
        post,
    )

    if created is None:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    return created


@router.get(
    "",
    response_model=list[PostResponse],
)
async def get_posts(
    user_id: int = Query(...),
    db: AsyncSession = Depends(get_db),
):

    return await PostService.get_posts(
        db,
        user_id,
    )


@router.get("/stats")
async def post_stats(
    db: AsyncSession = Depends(get_db),
):

    return await PostService.get_post_stats(db)