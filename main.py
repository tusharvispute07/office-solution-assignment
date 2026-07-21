from fastapi import FastAPI

from app.api.users import router as user_router
from app.api.posts import router as post_router
from app.core.config import settings
from app.db.base import Base
from app.db.database import engine

# Register models
from app.models import User, Post

app = FastAPI(title=settings.APP_NAME)


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

app.include_router(user_router)
app.include_router(post_router)


@app.get("/")
async def root():
    return {"message": "Backend Assignment API"}