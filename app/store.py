import threading
from typing import Dict, List, Optional

from app.models import Employee, EmployeeCreate, EmployeeUpdate


class EmployeeStore:
    """Thread-safe in-memory storage for employees."""

    def __init__(self) -> None:
        self._employees: Dict[int, Employee] = {}
        self._next_id: int = 1
        self._lock = threading.Lock()

    def create(self, data: EmployeeCreate) -> Employee:
        with self._lock:
            employee = Employee(id=self._next_id, **data.model_dump())
            self._employees[employee.id] = employee
            self._next_id += 1
            return employee

    def get(self, employee_id: int) -> Optional[Employee]:
        return self._employees.get(employee_id)

    def list(self, department: Optional[str] = None) -> List[Employee]:
        employees = list(self._employees.values())
        if department is not None:
            employees = [e for e in employees if e.department.value == department]
        return employees

    def update(self, employee_id: int, data: EmployeeUpdate) -> Optional[Employee]:
        with self._lock:
            employee = self._employees.get(employee_id)
            if employee is None:
                return None
            updated = employee.model_copy(
                update=data.model_dump(exclude_unset=True)
            )
            self._employees[employee_id] = updated
            return updated

    def delete(self, employee_id: int) -> bool:
        with self._lock:
            return self._employees.pop(employee_id, None) is not None

    def reset(self) -> None:
        """Clear all data. Intended for tests."""
        with self._lock:
            self._employees.clear()
            self._next_id = 1
