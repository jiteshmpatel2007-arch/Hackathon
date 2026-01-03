from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import Dict

from database import Base, engine, get_db
from models import User, EmployeeProfile, Payroll
from schemas import UserCreate, UserBase
from auth import (
    create_user,
    authenticate_user,
    create_access_token,
    get_current_active_user,
)
from routers import employees, attendance, leave, payroll

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Dayflow HRMS")

@app.post("/auth/signup", response_model=UserBase)
def signup(user: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    db_user = create_user(db, user)
    # create empty profile and payroll
    profile = EmployeeProfile(user_id=db_user.id)
    payroll_obj = Payroll(user_id=db_user.id, base_salary=0, hra=0, allowances=0, deductions=0)
    db.add(profile)
    db.add(payroll_obj)
    db.commit()
    return db_user

@app.post("/auth/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> Dict[str, str]:
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/dashboard")
def dashboard(current_user: User = Depends(get_current_active_user)):
    return {
        "message": "Dashboard",
        "role": current_user.role,
        "user_id": current_user.id,
    }

app.include_router(employees.router)
app.include_router(attendance.router)
app.include_router(leave.router)
app.include_router(payroll.router)
