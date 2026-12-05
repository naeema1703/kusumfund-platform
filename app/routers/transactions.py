import uuid
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.security import verify_pin

router = APIRouter(prefix="/transactions", tags=["Wallet & Payments"])

class GatewayFundRequest(BaseModel):
    account_number: str
    amount: float = Field(..., gt=0)
    gateway: Literal["Paystack", "Flutterwave"]

class TransferRequest(BaseModel):
    sender_account: str
    recipient_account: str = Field(..., pattern="^[0-9]{10}$")
    amount: float = Field(..., gt=0)
    pin: str = Field(..., pattern="^[0-9]{4}$")

class ActionRequest(BaseModel):
    account_number: str
    amount: float = Field(..., gt=0)
    pin: str = Field(..., pattern="^[0-9]{4}$")
    details: str = ""

def get_verified_user(db: Session, account_number: str, pin: str) -> User:
    user = db.query(User).filter(User.account_number == account_number).first()
    if not user:
        raise HTTPException(status_code=404, detail="Account not found")
    if not verify_pin(pin, user.hashed_pin):
        raise HTTPException(status_code=401, detail="Invalid 4-digit PIN")
    return user

@router.post("/fund")
def fund_via_gateway(data: GatewayFundRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.account_number == data.account_number).first()
    if not user:
        raise HTTPException(status_code=404, detail="Account not found")
    ref = f"{data.gateway[:3].upper()}-{uuid.uuid4().hex[:8].upper()}"
    user.balance += data.amount
    db.commit()
    return {"message": f"₦{data.amount:,.2f} funded via {data.gateway} (Ref: {ref})", "balance": user.balance, "savings_balance": user.savings_balance}

@router.post("/transfer")
def transfer_funds(data: TransferRequest, db: Session = Depends(get_db)):
    if data.sender_account == data.recipient_account:
        raise HTTPException(status_code=400, detail="Cannot transfer to your own account")
    sender = get_verified_user(db, data.sender_account, data.pin)
    recipient = db.query(User).filter(User.account_number == data.recipient_account).first()
    if not recipient:
        raise HTTPException(status_code=404, detail="Recipient account not found")
    if sender.balance < data.amount:
        raise HTTPException(status_code=400, detail="Insufficient wallet balance")
    sender.balance -= data.amount
    recipient.balance += data.amount
    db.commit()
    return {"message": f"Sent ₦{data.amount:,.2f} to {recipient.full_name}", "balance": sender.balance, "savings_balance": sender.savings_balance}

@router.post("/withdraw")
def withdraw_funds(data: ActionRequest, db: Session = Depends(get_db)):
    user = get_verified_user(db, data.account_number, data.pin)
    if user.balance < data.amount:
        raise HTTPException(status_code=400, detail="Insufficient wallet balance")
    user.balance -= data.amount
    db.commit()
    return {"message": f"Withdrew ₦{data.amount:,.2f} to {data.details or 'External Bank'}", "balance": user.balance, "savings_balance": user.savings_balance}

@router.post("/save")
def save_funds(data: ActionRequest, db: Session = Depends(get_db)):
    user = get_verified_user(db, data.account_number, data.pin)
    if user.balance < data.amount:
        raise HTTPException(status_code=400, detail="Insufficient wallet balance")
    user.balance -= data.amount
    user.savings_balance += data.amount
    db.commit()
    return {"message": f"Moved ₦{data.amount:,.2f} to KusumSave Vault", "balance": user.balance, "savings_balance": user.savings_balance}

@router.post("/bills")
def buy_airtime_or_data(data: ActionRequest, db: Session = Depends(get_db)):
    user = get_verified_user(db, data.account_number, data.pin)
    if user.balance < data.amount:
        raise HTTPException(status_code=400, detail="Insufficient wallet balance")
    user.balance -= data.amount
    db.commit()
    return {"message": f"Purchased ₦{data.amount:,.2f} {data.details}", "balance": user.balance, "savings_balance": user.savings_balance}
