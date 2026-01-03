from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from datetime import date

from database import get_db
from models import User, Attendance
from schemas import AttendanceCreate, AttendanceOut
from auth import get_current_active_user, get_current_hr_user

router = APIRouter(prefix="/attendance", tags=["Attendance"])

@router.post("/check", response_model=AttendanceOut)
def mark_attendance(
    payload: AttendanceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    record = Attendance(
        user_id=current_user.id,
        date=payload.date,
        status=payload.status,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

@router.get("/me", response_model=List[AttendanceOut])
def get_my_attendance(
    start: date,
    end: date,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    records = (
        db.query(Attendance)
        .filter(
            Attendance.user_id == current_user.id,
            Attendance.date >= start,
            Attendance.date <= end,
        )
        .all()
    )
    return records

@router.get("/employee/{employee_id}", response_model=List[AttendanceOut])
def get_employee_attendance(
    employee_id: int,
    start: date,
    end: date,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_hr_user),
):
    records = (
        db.query(Attendance)
        .filter(
            Attendance.user_id == employee_id,
            Attendance.date >= start,
            Attendance.date <= end,
        )
        .all()
    )
    return records
