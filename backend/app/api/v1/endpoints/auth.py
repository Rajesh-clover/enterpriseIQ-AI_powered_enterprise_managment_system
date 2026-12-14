
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.auth import RegisterRequest, TokenResponse, LoginRequest
from app.schemas.user import UserResponse
from app.services.auth_service import register_user, authenticate_user
from app.core.security import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=201)
def register(
    data: RegisterRequest,
    db: Session = Depends(get_db)
):
    return register_user(
        db,
        data.full_name,
        data.email,
        data.password,
        data.department_id
    )


@router.post("/login", response_model=TokenResponse)
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):
    token = authenticate_user(db, data.email, data.password)

    return TokenResponse(
        access_token=token,
        token_type="bearer"
    )


@router.post("/logout")
def logout(
    current: User = Depends(get_current_user)
):
    return {
        "message": "Logged out successfully. Discard access token client-side."
    }


@router.get("/me", response_model=UserResponse)
def me(
    current: User = Depends(get_current_user)
):
    return current
