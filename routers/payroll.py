from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import User, Payroll
from schemas import PayrollBase, PayrollOut
from auth import get_current_active_user, get_current_hr_user

router = APIRouter(prefix="/payroll", tags=["Payroll"])

@router.get("/me", response_model=PayrollOut)
def get_my_payroll(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    payroll = db.query(Payroll).filter(Payroll.user_id == current_user.id).first()
    if not payroll:
        raise HTTPException(status_code=404, detail="Payroll not found")
    return payroll

@router.put("/{user_id}", response_model=PayrollOut)
def upsert_payroll_for_employee(
    user_id: int,
    payload: PayrollBase,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_hr_user),
):
    payroll = db.query(Payroll).filter(Payroll.user_id == user_id).first()
    if not payroll:
        payroll = Payroll(user_id=user_id)
        db.add(payroll)
    payroll.base_salary = payload.base_salary
    payroll.hra = payload.hra
    payroll.allowances = payload.allowances
    payroll.deductions = payload.deductions
    db.commit()
    db.refresh(payroll)
    return payroll
