from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.security import verify_pin

router = APIRouter(prefix="/transactions", tags=["Transactions"])

# Input schema for funding a wallet
class FundRequest(BaseModel):
    account_number: str = Field(..., pattern="^[0-9]{10}$")
    amount: float = Field(..., gt=0, example=5000.0)

# Input schema for transferring funds between users
class TransferRequest(BaseModel):
    sender_account: str = Field(..., pattern="^[0-9]{10}$")
    recipient_account: str = Field(..., pattern="^[0-9]{10}$")
    amount: float = Field(..., gt=0, example=1500.0)
    pin: str = Field(..., pattern="^[0-9]{4}$", example="1234")

@router.post("/fund")
def fund_wallet(data: FundRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.account_number == data.account_number).first()
    if not user:
        raise HTTPException(status_code=404, detail="Account not found")

    user.balance += data.amount
    db.commit()
    db.refresh(user)
    return {"message": "Wallet funded successfully", "new_balance": user.balance}

@router.post("/transfer")
def transfer_funds(data: TransferRequest, db: Session = Depends(get_db)):
    if data.sender_account == data.recipient_account:
        raise HTTPException(status_code=400, detail="Cannot transfer to the same account")

    sender = db.query(User).filter(User.account_number == data.sender_account).first()
    recipient = db.query(User).filter(User.account_number == data.recipient_account).first()

    if not sender or not recipient:
        raise HTTPException(status_code=404, detail="Sender or recipient account not found")
    if not verify_pin(data.pin, sender.hashed_pin):
        raise HTTPException(status_code=401, detail="Invalid transaction PIN")
    if sender.balance < data.amount:
        raise HTTPException(status_code=400, detail="Insufficient balance")

    # Deduct from sender and credit recipient atomically
    sender.balance -= data.amount
    recipient.balance += data.amount
    db.commit()

    return {
        "message": f"Transferred ₦{data.amount:,.2f} to {recipient.full_name}",
        "sender_new_balance": sender.balance
    }
