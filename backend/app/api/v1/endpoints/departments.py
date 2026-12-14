from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.core.security import get_current_user, require_admin
from app.models.user import User
from app.models.department import Department
from app.schemas.department import DepartmentRequest, DepartmentResponse

router = APIRouter()
@router.get("", response_model=list[DepartmentResponse])
def list_departments(db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    return db.query(Department).order_by(Department.name).all()
@router.post("", response_model=DepartmentResponse, status_code=201)
def create_department(data: DepartmentRequest, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    if db.query(Department).filter(Department.name == data.name).first(): raise HTTPException(409, "Department exists")
    item = Department(**data.model_dump()); db.add(item); db.commit(); db.refresh(item); return item
@router.patch("/{department_id}", response_model=DepartmentResponse)
def update_department(department_id: int, data: DepartmentRequest, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    item = db.get(Department, department_id)
    if not item: raise HTTPException(404, "Department not found")
    item.name = data.name; item.description = data.description
    db.commit(); db.refresh(item); return item
@router.delete("/{department_id}", status_code=204)
def delete_department(department_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    item = db.get(Department, department_id)
    if not item: raise HTTPException(404, "Department not found")
    if db.query(User).filter(User.department_id == department_id).first(): raise HTTPException(409, "Department has users")
    db.delete(item); db.commit()
