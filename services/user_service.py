from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, status
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate

from app.core.cache import (
    get_cache,
    set_cache,
    delete_cache,
    delete_cache_pattern,
)


class UserService:

    @staticmethod
    async def create_user(
        db: AsyncSession,
        user_data: UserCreate,
    ) -> User:
        # Check if email is already taken to prevent database IntegrityError (500)
        existing_user = await db.execute(
            select(User).where(User.email == user_data.email)
        )
        if existing_user.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )

        user = User(**user_data.model_dump())

        db.add(user)

        await db.commit()
        await db.refresh(user)

        # Invalidate users list cache
        await delete_cache_pattern("users:*")

        return user

    @staticmethod
    async def get_users(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 10,
    ):

        cache_key = f"users:{skip}:{limit}"

        cached = await get_cache(cache_key)

        if cached:
            print("CACHE HIT")

            return cached

        print("CACHE MISS")

        result = await db.execute(
            select(User)
            .offset(skip)
            .limit(limit)
        )

        users = result.scalars().all()

        serialized = [
            {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "created_at": user.created_at.isoformat(),
            }
            for user in users
        ]

        await set_cache(
            cache_key,
            serialized,
        )

        # Return serialized dicts consistently (for both cache hit and miss)
        return serialized

    @staticmethod
    async def get_user_by_id(
        db: AsyncSession,
        user_id: int,
    ):

        result = await db.execute(
            select(User).where(User.id == user_id)
        )

        return result.scalar_one_or_none()

    @staticmethod
    async def update_user(
        db: AsyncSession,
        user: User,
        user_data: UserUpdate,
    ):

        update_data = user_data.model_dump(exclude_unset=True)

        # Check if the new email is already registered by another user
        if "email" in update_data and update_data["email"] != user.email:
            existing_user = await db.execute(
                select(User).where(User.email == update_data["email"])
            )
            if existing_user.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered",
                )

        for field, value in update_data.items():
            setattr(user, field, value)

        await db.commit()
        await db.refresh(user)

        # Invalidate users list cache
        await delete_cache_pattern("users:*")

        return user

    @staticmethod
    async def delete_user(
        db: AsyncSession,
        user: User,
    ):

        await db.delete(user)
        await db.commit()

        # Invalidate users list cache
        await delete_cache_pattern("users:*")

    @staticmethod
    async def search_users(
        db: AsyncSession,
        name: str | None = None,
        created_after: datetime | None = None,
        skip: int = 0,
        limit: int = 10,
    ):

        query = select(User)

        if name:
            query = query.where(
                User.name.ilike(f"%{name}%")
            )

        if created_after:
            query = query.where(
                User.created_at >= created_after
            )

        query = query.offset(skip).limit(limit)

        result = await db.execute(query)

        return result.scalars().all()
    

    @staticmethod
    async def get_user_stats(
        db: AsyncSession,
    ):

        total_users = await db.scalar(
            select(func.count(User.id))
        )

        # Use timezone-aware datetime.now(timezone.utc) to match User.created_at
        last_week = datetime.now(timezone.utc) - timedelta(days=7)

        recent_users = await db.scalar(
            select(func.count(User.id))
            .where(User.created_at >= last_week)
        )

        # Use group_by on the expression instead of the label name for database-agnostic compliance
        domain_expr = func.split_part(User.email, "@", 2)
        domain_query = await db.execute(
            select(
                domain_expr.label("domain"),
                func.count(User.id),
            )
            .group_by(domain_expr)
        )

        domains = [
            {
                "domain": row[0],
                "count": row[1],
            }
            for row in domain_query
        ]

        return {
            "total_users": total_users,
            "users_last_7_days": recent_users,
            "users_by_domain": domains,
        }