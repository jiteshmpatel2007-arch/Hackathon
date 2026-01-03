from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import User, LeaveRequest
from schemas import LeaveCreate, LeaveOut, LeaveUpdateStatus
from auth import get_current_active_user, get_current_hr_user

router = APIRouter(prefix="/leave", tags=["Leave"])

@router.post("/apply", response_model=LeaveOut)
def apply_leave(
    payload: LeaveCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    leave = LeaveRequest(
        user_id=current_user.id,
        leave_type=payload.leave_type,
        start_date=payload.start_date,
        end_date=payload.end_date,
        remarks=payload.remarks,
    )
    db.add(leave)
    db.commit()
    db.refresh(leave)
    return leave

@router.get("/me", response_model=List[LeaveOut])
def my_leave_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    leaves = db.query(LeaveRequest).filter(LeaveRequest.user_id == current_user.id).all()
    return leaves

@router.get("/all", response_model=List[LeaveOut])
def all_leave_requests(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_hr_user),
):
    return db.query(LeaveRequest).all()

@router.patch("/{leave_id}/status", response_model=LeaveOut)
def update_leave_status(
    leave_id: int,
    payload: LeaveUpdateStatus,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_hr_user),
):
    leave = db.query(LeaveRequest).filter(LeaveRequest.id == leave_id).first()
    if not leave:
        raise HTTPException(status_code=404, detail="Leave not found")
    leave.status = payload.status
    leave.admin_comment = payload.admin_comment
    db.commit()
    db.refresh(leave)
    return leave
