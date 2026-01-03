from sqlalchemy import Column, Integer, String, Boolean, Date, Enum, ForeignKey, Float
from sqlalchemy.orm import relationship
from database import Base
import enum

class UserRole(str, enum.Enum):
    EMPLOYEE = "EMPLOYEE"
    HR = "HR"

class LeaveStatus(str, enum.Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"

class AttendanceStatus(str, enum.Enum):
    PRESENT = "PRESENT"
    ABSENT = "ABSENT"
    HALF_DAY = "HALF_DAY"
    LEAVE = "LEAVE"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.EMPLOYEE)
    is_active = Column(Boolean, default=True)

    profile = relationship("EmployeeProfile", back_populates="user", uselist=False)
    attendance_records = relationship("Attendance", back_populates="user")
    leave_requests = relationship("LeaveRequest", back_populates="user")
    payroll = relationship("Payroll", back_populates="user", uselist=False)

class EmployeeProfile(Base):
    __tablename__ = "employee_profiles"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    full_name = Column(String)
    address = Column(String)
    phone = Column(String)
    job_title = Column(String)
    department = Column(String)
    salary_structure = Column(String)  # can store JSON/text

    user = relationship("User", back_populates="profile")

class Attendance(Base):
    __tablename__ = "attendance"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    date = Column(Date, index=True)
    status = Column(Enum(AttendanceStatus))

    user = relationship("User", back_populates="attendance_records")

class LeaveRequest(Base):
    __tablename__ = "leave_requests"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    leave_type = Column(String)  # Paid, Sick, Unpaid, etc.
    start_date = Column(Date)
    end_date = Column(Date)
    remarks = Column(String)
    status = Column(Enum(LeaveStatus), default=LeaveStatus.PENDING)
    admin_comment = Column(String, nullable=True)

    user = relationship("User", back_populates="leave_requests")

class Payroll(Base):
    __tablename__ = "payroll"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    base_salary = Column(Float, default=0)
    hra = Column(Float, default=0)
    allowances = Column(Float, default=0)
    deductions = Column(Float, default=0)

    user = relationship("User", back_populates="payroll")
