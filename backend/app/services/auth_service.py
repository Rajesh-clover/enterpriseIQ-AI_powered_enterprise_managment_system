from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.department import Department
from app.repositories.user_repository import get_by_email
from app.core.security import hash_password, verify_password, create_access_token

def register_user(db: Session, full_name: str, email: str, password: str, department_id: int | None):
    email = email.lower()
    if get_by_email(db, email): raise HTTPException(409, "Email already registered")
    if department_id is not None and not db.get(Department, department_id): raise HTTPException(404, "Department not found")
    user = User(full_name=full_name, email=email, password_hash=hash_password(password), role="EMPLOYEE", department_id=department_id)
    db.add(user); db.commit(); db.refresh(user)
    return user

def create_admin_user(
    db: Session,
    full_name: str,
    email: str,
    password: str
):
    email = email.lower()

    if get_by_email(db, email):
        raise HTTPException(409, "Email already registered")

    user = User(
        full_name=full_name,
        email=email,
        password_hash=hash_password(password),
        role="ADMIN",
        department_id=None
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def authenticate_user(db: Session, email: str, password: str):
    user = get_by_email(db, email)
    if not user or not verify_password(password, user.password_hash) or not user.is_active:
        raise HTTPException(401, "Incorrect email or password")
    return create_access_token(user.id)
