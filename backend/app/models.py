
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


# User registration
class UserCreate(BaseModel):
    name: str = Field(min_length=1)
    email: str
    phone_number: str = Field(
        pattern=r"^\+[1-9]\d{7,14}$"
    )
    password: str = Field(min_length=8)


# User login
class UserLogin(BaseModel):
    email: str
    password: str


# User information stored by the application
class UserData(BaseModel):
    name: str
    email: str
    role: Literal["flat_admin", "member"] = "member"


# Electricity bill details
class BillDetails(BaseModel):
    billing_period_start: date
    billing_period_end: date
    units_consumed: float = Field(gt=0)
    total_amount: float = Field(gt=0)
    due_date: date


# Number of days a member stayed in the flat
class MemberStay(BaseModel):
    member_id: str
    days_stayed: int = Field(gt=0)


# Payment status
class PaymentUpdate(BaseModel):
    is_paid: bool
# Request model for splitting an electricity bill
class BillSplitRequest(BaseModel):
    members: list[MemberStay]
