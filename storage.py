import json
import os
from datetime import datetime

DATA_FILE = "kusumfund_data.json"

def load_users() -> dict:
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_users(users: dict) -> None:
    with open(DATA_FILE, "w") as f:
        json.dump(users, f, indent=2)

def record_tx(user: dict, tx_type: str, amount: float, note: str) -> None:
    user["transactions"].append({
        "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "type": tx_type,
        "amount": amount,
        "note": note
    })
