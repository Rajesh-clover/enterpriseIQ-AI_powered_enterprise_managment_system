"""
Version 1 API Router.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    users,
    departments,
    conversations,
    feedback,
    chat,
)

api_router = APIRouter()

api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"],
)

api_router.include_router(
    users.router,
    prefix="/users",
    tags=["Users"],
)

api_router.include_router(
    departments.router,
    prefix="/departments",
    tags=["Departments"],
)

api_router.include_router(
    conversations.router,
    prefix="/conversations",
    tags=["Conversations"],
)

api_router.include_router(
    feedback.router,
    prefix="/feedback",
    tags=["Feedback"],
)

api_router.include_router(
    chat.router,
)