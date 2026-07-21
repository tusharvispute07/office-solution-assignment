from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.post import Post
from app.models.user import User
from app.schemas.post import PostCreate


class PostService:

    @staticmethod
    async def create_post(
        db: AsyncSession,
        post_data: PostCreate,
    ):

        # Verify user exists
        result = await db.execute(
            select(User).where(User.id == post_data.user_id)
        )

        user = result.scalar_one_or_none()

        if user is None:
            return None

        post = Post(**post_data.model_dump())

        db.add(post)

        await db.commit()
        await db.refresh(post)

        return post

    @staticmethod
    async def get_posts(
        db: AsyncSession,
        user_id: int,
    ):

        result = await db.execute(
            select(Post)
            .where(Post.user_id == user_id)
            .order_by(Post.created_at.desc())
        )

        return result.scalars().all()

    @staticmethod
    async def get_post_stats(
        db: AsyncSession,
    ):

        result = await db.execute(
            select(
                User.id,
                User.name,
                func.count(Post.id).label("post_count"),
            )
            .outerjoin(Post)
            .group_by(User.id, User.name)
            .order_by(User.id)
        )

        return [
            {
                "user_id": row.id,
                "name": row.name,
                "post_count": row.post_count,
            }
            for row in result
        ]