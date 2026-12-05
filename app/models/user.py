from sqlalchemy import Column, Integer, String, Float
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone_number = Column(String, unique=True, index=True, nullable=False) # Nigerian phone number
    kyc_type = Column(String, nullable=False)                              # "NIN" or "BVN"
    kyc_hash = Column(String, unique=True, nullable=False)                 # Hashed 11-digit NIN/BVN
    hashed_pin = Column(String, nullable=False)
    account_number = Column(String, unique=True, index=True)
    balance = Column(Float, default=0.0)
