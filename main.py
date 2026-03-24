from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from datetime import date
import models, schemas, crud, database
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="HRMS Lite API")

# Configure CORS for frontend access
origins = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Employee Endpoints ---

@app.get("/employees", response_model=List[schemas.Employee])
def read_employees(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    employees = crud.get_employees(db, skip=skip, limit=limit)
    return employees

@app.post("/employees", response_model=schemas.Employee)
def create_employee(employee: schemas.EmployeeCreate, db: Session = Depends(database.get_db)):
    db_employee = crud.get_employee(db, employee_id=employee.employee_id)
    if db_employee:
        raise HTTPException(status_code=400, detail="Employee ID already registered")
    
    db_email = crud.get_employee_by_email(db, email=employee.email)
    if db_email:
        raise HTTPException(status_code=400, detail="Email already registered")
        
    return crud.create_employee(db=db, employee=employee)

@app.delete("/employees/{employee_id}")
def delete_employee(employee_id: str, db: Session = Depends(database.get_db)):
    success = crud.delete_employee(db, employee_id=employee_id)
    if not success:
        raise HTTPException(status_code=404, detail="Employee not found")
    return {"message": "Employee deleted successfully"}

# --- Attendance Endpoints ---

@app.post("/employees/{employee_id}/attendance", response_model=schemas.Attendance)
def mark_attendance(employee_id: str, attendance: schemas.AttendanceCreate, db: Session = Depends(database.get_db)):
    db_employee = crud.get_employee(db, employee_id=employee_id)
    if not db_employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return crud.mark_attendance(db, employee_id=employee_id, attendance=attendance)

@app.get("/employees/{employee_id}/attendance", response_model=List[schemas.Attendance])
def get_attendance(employee_id: str, db: Session = Depends(database.get_db)):
    db_employee = crud.get_employee(db, employee_id=employee_id)
    if not db_employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return crud.get_attendance_by_employee(db, employee_id=employee_id)

@app.get("/attendance/today", response_model=List[schemas.Attendance])
def get_today_attendance(db: Session = Depends(database.get_db)):
    today = date.today()
    return crud.get_attendance_by_date(db, today)

# --- Dashboard Dashboard ---

@app.get("/dashboard/summary")
def get_dashboard_summary(db: Session = Depends(database.get_db)):
    employees = crud.get_employees(db)
    today = date.today()
    attendance_today = crud.get_attendance_by_date(db, today)
    present_today = len([a for a in attendance_today if a.status == "Present"])
    
    return {
        "total_employees": len(employees),
        "total_present_today": present_today,
        "attendance_rate": (present_today / len(employees) * 100) if len(employees) > 0 else 0
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
