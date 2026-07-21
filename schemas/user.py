from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


class UserBase(BaseModel):
    name: str
    email: EmailStr


class UserCreate(UserBase):
    """
    Schema used when creating a user.
    """
    pass


class UserUpdate(BaseModel):
    """
    All fields are optional for updates.
    """
    name: str | None = None
    email: EmailStr | None = None


class UserResponse(UserBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class DomainStats(BaseModel):
    domain: str
    count: int


class UserStatsResponse(BaseModel):
    total_users: int
    users_last_7_days: int
    users_by_domain: list[DomainStats]