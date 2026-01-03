from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import date
from models import UserRole, LeaveStatus, AttendanceStatus

class UserCreate(BaseModel):
    employee_id: str
    email: EmailStr
    password: str
    role: UserRole

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserBase(BaseModel):
    id: int
    employee_id: str
    email: EmailStr
    role: UserRole

    class Config:
        from_attributes = True

class EmployeeProfileBase(BaseModel):
    full_name: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    job_title: Optional[str] = None
    department: Optional[str] = None
    salary_structure: Optional[str] = None

class EmployeeProfileCreate(EmployeeProfileBase):
    pass

class EmployeeProfileOut(EmployeeProfileBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True

class AttendanceCreate(BaseModel):
    date: date
    status: AttendanceStatus

class AttendanceOut(BaseModel):
    id: int
    date: date
    status: AttendanceStatus

    class Config:
        from_attributes = True

class LeaveCreate(BaseModel):
    leave_type: str
    start_date: date
    end_date: date
    remarks: Optional[str] = None

class LeaveUpdateStatus(BaseModel):
    status: LeaveStatus
    admin_comment: Optional[str] = None

class LeaveOut(BaseModel):
    id: int
    leave_type: str
    start_date: date
    end_date: date
    remarks: Optional[str]
    status: LeaveStatus
    admin_comment: Optional[str]

    class Config:
        from_attributes = True

class PayrollBase(BaseModel):
    base_salary: float
    hra: float
    allowances: float
    deductions: float

class PayrollOut(PayrollBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True
