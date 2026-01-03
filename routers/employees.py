from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import User, EmployeeProfile
from schemas import EmployeeProfileCreate, EmployeeProfileOut, UserBase
from auth import get_current_active_user, get_current_hr_user

router = APIRouter(prefix="/employees", tags=["Employees"])

@router.get("/me", response_model=EmployeeProfileOut)
def get_my_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    profile = db.query(EmployeeProfile).filter(EmployeeProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile

@router.put("/me", response_model=EmployeeProfileOut)
def update_my_profile(
    profile_data: EmployeeProfileCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    profile = db.query(EmployeeProfile).filter(EmployeeProfile.user_id == current_user.id).first()
    if not profile:
        profile = EmployeeProfile(user_id=current_user.id)
        db.add(profile)
    for field, value in profile_data.dict(exclude_unset=True).items():
        setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return profile

@router.get("/", response_model=List[UserBase])
def list_employees(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_hr_user),
):
    users = db.query(User).all()
    return users
