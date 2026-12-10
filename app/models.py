from enum import Enum
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class Department(str, Enum):
    ENGINEERING = "engineering"
    PRODUCT = "product"
    DESIGN = "design"
    HR = "hr"
    FINANCE = "finance"
    SALES = "sales"
    MARKETING = "marketing"


class EmployeeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, examples=["Jane Doe"])
    email: EmailStr = Field(..., examples=["jane.doe@example.com"])
    department: Department = Field(..., examples=["engineering"])
    role: str = Field(..., min_length=1, max_length=100, examples=["Software Engineer"])
    salary: float = Field(..., ge=0, examples=[75000.0])


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    department: Optional[Department] = None
    role: Optional[str] = Field(None, min_length=1, max_length=100)
    salary: Optional[float] = Field(None, ge=0)


class Employee(EmployeeBase):
    id: int
