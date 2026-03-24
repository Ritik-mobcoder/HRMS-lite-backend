from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from datetime import date as date_type

class AttendanceBase(BaseModel):
    date: date_type
    status: str # Present / Absent

class AttendanceCreate(AttendanceBase):
    pass

class Attendance(AttendanceBase):
    id: int
    employee_id: str

    class Config:
        from_attributes = True

class EmployeeBase(BaseModel):
    employee_id: str
    full_name: str
    email: EmailStr
    department: str

class EmployeeCreate(EmployeeBase):
    pass

class Employee(EmployeeBase):
    id: int
    attendance_records: List[Attendance] = []

    class Config:
        from_attributes = True

class DashboardSummary(BaseModel):
    total_employees: int
    total_present_today: int
    recent_attendance: List[Attendance]
