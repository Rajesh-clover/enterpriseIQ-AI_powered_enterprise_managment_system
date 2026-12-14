from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field
class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: str
    department_id: int | None
    is_active: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    department_id: int | None = None
    role: str | None = None
    is_active: bool | None = None
