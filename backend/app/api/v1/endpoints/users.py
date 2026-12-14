from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.core.security import get_current_user, require_admin
from app.models.user import User
from app.models.department import Department
from app.schemas.user import UserResponse, UserUpdate

router = APIRouter()
@router.get("", response_model=list[UserResponse])
def all_users(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return db.query(User).order_by(User.id).all()
@router.get("/{user_id}", response_model=UserResponse)
def user_by_id(user_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    if current.role != "ADMIN" and current.id != user_id: raise HTTPException(403, "Not allowed")
    user = db.get(User, user_id)
    if not user: raise HTTPException(404, "User not found")
    return user
@router.patch("/{user_id}", response_model=UserResponse)
def update_user(user_id: int, data: UserUpdate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    user = db.get(User, user_id)
    if not user: raise HTTPException(404, "User not found")
    values = data.model_dump(exclude_unset=True)
    if "role" in values and values["role"] not in ("ADMIN", "EMPLOYEE"): raise HTTPException(400, "Role must be ADMIN or EMPLOYEE")
    dep_id = values.get("department_id")
    if dep_id is not None and not db.get(Department, dep_id): raise HTTPException(404, "Department not found")
    for k, v in values.items(): setattr(user, k, v)
    db.commit(); db.refresh(user); return user
@router.delete("/{user_id}", status_code=204)
def deactivate_user(user_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    user = db.get(User, user_id)
    if not user: raise HTTPException(404, "User not found")
    if user.id == admin.id: raise HTTPException(400, "Cannot deactivate own account")
    user.is_active = False; db.commit()
