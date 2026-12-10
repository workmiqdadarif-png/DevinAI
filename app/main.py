from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query, status

from app.models import Department, Employee, EmployeeCreate, EmployeeUpdate
from app.store import EmployeeStore

app = FastAPI(
    title="Employee Management API",
    description="A REST API for managing employees, built with FastAPI.",
    version="1.0.0",
)

store = EmployeeStore()


@app.get("/health", tags=["health"])
def health_check() -> dict:
    return {"status": "ok"}


@app.post(
    "/employees",
    response_model=Employee,
    status_code=status.HTTP_201_CREATED,
    tags=["employees"],
    summary="Add a new employee",
)
def create_employee(payload: EmployeeCreate) -> Employee:
    return store.create(payload)


@app.get(
    "/employees",
    response_model=List[Employee],
    tags=["employees"],
    summary="List all employees, optionally filtered by department",
)
def list_employees(department: Optional[Department] = Query(None)) -> List[Employee]:
    return store.list(department.value if department else None)


@app.get(
    "/employees/{employee_id}",
    response_model=Employee,
    tags=["employees"],
    summary="Retrieve employee details",
)
def get_employee(employee_id: int) -> Employee:
    employee = store.get(employee_id)
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee {employee_id} not found",
        )
    return employee


@app.put(
    "/employees/{employee_id}",
    response_model=Employee,
    tags=["employees"],
    summary="Update employee information",
)
def update_employee(employee_id: int, payload: EmployeeUpdate) -> Employee:
    employee = store.update(employee_id, payload)
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee {employee_id} not found",
        )
    return employee


@app.delete(
    "/employees/{employee_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["employees"],
    summary="Delete an employee",
)
def delete_employee(employee_id: int) -> None:
    if not store.delete(employee_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee {employee_id} not found",
        )
