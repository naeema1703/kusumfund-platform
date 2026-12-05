import random
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, UserLogin
from app.security import hash_pin, verify_pin

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    hashed_kyc = hash_pin(user_data.kyc_number)

    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    if db.query(User).filter(User.phone_number == user_data.phone_number).first():
        raise HTTPException(status_code=400, detail="Phone number already registered")
    if db.query(User).filter(User.kyc_hash == hashed_kyc).first():
        raise HTTPException(status_code=400, detail=f"{user_data.kyc_type} already linked to an account")

    account_number = str(random.randint(1000000000, 9999999999))

    new_user = User(
        full_name=user_data.full_name,
        email=user_data.email,
        phone_number=user_data.phone_number,
        kyc_type=user_data.kyc_type,
        kyc_hash=hashed_kyc,
        hashed_pin=hash_pin(user_data.pin),
        account_number=account_number,
        balance=0.0
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login")
def login_user(credentials: UserLogin, db: Session = Depends(get_db)):
    # Look up user by EITHER 10-digit account number OR 11-digit phone number
    user = db.query(User).filter(
        (User.account_number == credentials.identifier) |
        (User.phone_number == credentials.identifier)
    ).first()

    if not user or not verify_pin(credentials.pin, user.hashed_pin):
        raise HTTPException(status_code=401, detail="Invalid account/phone number or PIN")

    return {
        "message": f"Welcome back, {user.full_name}",
        "full_name": user.full_name,
        "account_number": user.account_number,
        "phone_number": user.phone_number,
        "balance": user.balance,
        "kyc_verified": True
    }
