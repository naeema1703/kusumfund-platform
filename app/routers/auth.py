import random
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.security import hash_pin, verify_pin

router = APIRouter(prefix="/auth", tags=["Authentication & OTP"])

# Temporary in-memory store for simulated SMS OTP codes
otp_store = {}

class RegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2)
    email: EmailStr
    phone_number: str = Field(..., pattern="^0(70|80|81|90|91)[0-9]{8}$")
    nin: str = Field(..., pattern="^[0-9]{11}$")
    bvn: Optional[str] = Field(None, pattern="^([0-9]{11})?$")
    home_address: str = Field(..., min_length=5)
    town: str = Field(..., min_length=2)
    date_of_birth: str = Field(..., min_length=4)
    pin: str = Field(..., pattern="^[0-9]{4}$")
    device_id: str = Field(..., min_length=4)

class LoginStep1Request(BaseModel):
    identifier: str = Field(..., min_length=10, max_length=11)
    pin: str = Field(..., pattern="^[0-9]{4}$")
    device_id: str = Field(..., min_length=4)

class VerifyOTPRequest(BaseModel):
    account_number: str
    otp: str
    device_id: str

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(data: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail="Email address already registered")
    if db.query(User).filter(User.phone_number == data.phone_number).first():
        raise HTTPException(status_code=400, detail="Phone number already registered")
    if db.query(User).filter(User.nin_hash == hash_pin(data.nin)).first():
        raise HTTPException(status_code=400, detail="NIN already linked to an existing account")

    account_number = str(random.randint(1000000000, 9999999999))
    otp_code = str(random.randint(100000, 999999))
    otp_store[account_number] = otp_code

    new_user = User(
        full_name=data.full_name,
        email=data.email,
        phone_number=data.phone_number,
        nin_hash=hash_pin(data.nin),
        bvn_hash=hash_pin(data.bvn) if data.bvn else None,
        home_address=data.home_address,
        town=data.town,
        date_of_birth=data.date_of_birth,
        hashed_pin=hash_pin(data.pin),
        account_number=account_number,
        balance=0.0,
        savings_balance=0.0,
        trusted_device_id=data.device_id
    )
    db.add(new_user)
    db.commit()

    print(f"[SMS GATEWAY] KusumFund OTP for {data.phone_number} (Acct {account_number}): {otp_code}")
    return {
        "message": f"OTP sent to {data.phone_number} & Account {account_number}",
        "account_number": account_number,
        "simulated_sms_otp": otp_code
    }

@router.post("/login")
def login_step1(creds: LoginStep1Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(
        (User.account_number == creds.identifier) | (User.phone_number == creds.identifier)
    ).first()

    if not user or not verify_pin(creds.pin, user.hashed_pin):
        raise HTTPException(status_code=401, detail="Invalid phone/account number or PIN")

    is_new_device = user.trusted_device_id != creds.device_id
    otp_code = str(random.randint(100000, 999999))
    otp_store[user.account_number] = otp_code

    alert = "New device detected! Verify OTP to authorize login." if is_new_device else "Login OTP sent to your registered phone."
    print(f"[SMS GATEWAY] {alert} OTP: {otp_code}")

    return {
        "requires_otp": True,
        "new_device_detected": is_new_device,
        "message": alert,
        "account_number": user.account_number,
        "simulated_sms_otp": otp_code
    }

@router.post("/verify-otp")
def verify_otp(data: VerifyOTPRequest, db: Session = Depends(get_db)):
    expected = otp_store.get(data.account_number)
    if not expected or expected != data.otp:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP code")

    user = db.query(User).filter(User.account_number == data.account_number).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Trust this device after successful OTP verification
    user.trusted_device_id = data.device_id
    db.commit()
    otp_store.pop(data.account_number, None)

    return {
        "full_name": user.full_name,
        "account_number": user.account_number,
        "phone_number": user.phone_number,
        "town": user.town,
        "balance": user.balance,
        "savings_balance": user.savings_balance
    }
