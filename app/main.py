from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.database import engine, Base
from app.models import user
from app.routers import auth, transactions
import os

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="KusumFund",
    description="Digital Funding & Wallet Platform",
    version="1.0.0"
)

# Allow frontend HTML/JS to communicate with the FastAPI backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(transactions.router)

# Serve the frontend folder automatically at /app
os.makedirs("frontend", exist_ok=True)
app.mount("/app", StaticFiles(directory="frontend", html=True), name="frontend")

@app.get("/")
def health_check():
    return {"service": "KusumFund", "status": "running", "frontend_url": "http://127.0.0"}
