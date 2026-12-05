from typing import Literal
from pydantic import BaseModel, EmailStr, Field

class UserCreate(BaseModel):
    full_name: str = Field(..., min_length=2, example="Ummulkusum")
    email: EmailStr = Field(..., example="ummulkusum@example.com")
    phone_number: str = Field(..., pattern="^0[789][01][0-9]{8}$", example="08012345678")
    kyc_type: Literal["NIN", "BVN"] = Field(..., example="NIN")
    kyc_number: str = Field(..., pattern="^[0-9]{11}$", example="12345678901")
    pin: str = Field(..., pattern="^[0-9]{4}$", example="1234")

class UserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    phone_number: str
    kyc_type: str
    kyc_verified: bool = True
    account_number: str
    balance: float

    class Config:
        from_attributes = True
# Schema for logging in with account number and 4-digit PIN
class UserLogin(BaseModel):
    identifier: str = Field(..., min_length=10, max_length=11, example="08012345678")
    pin: str = Field(..., pattern="^[0-9]{4}$", example="1234")
