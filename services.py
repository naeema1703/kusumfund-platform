import random
import re
from security import hash_secret, verify_otp
from storage import save_users, record_tx

STATES = [
    "Abia", "Adamawa", "Akwa Ibom", "Anambra", "Bauchi", "Bayelsa", "Benue", "Borno",
    "Cross River", "Delta", "Ebonyi", "Edo", "Ekiti", "Enugu", "FCT - Abuja", "Gombe",
    "Imo", "Jigawa", "Kaduna", "Kano", "Katsina", "Kebbi", "Kogi", "Kwara", "Lagos",
    "Nasarawa", "Niger", "Ogun", "Ondo", "Osun", "Oyo", "Plateau", "Rivers", "Sokoto",
    "Taraba", "Yobe", "Zamfara"
]

def register_user(users: dict) -> None:
    print("\n--- KusumFund KYC Account Registration ---")
    name = input("Full Name: ").strip()
    if len(name) < 2:
        return print("Error: Name is too short.")

    email = input("Email Address: ").strip().lower()
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return print("Error: Invalid email format.")

    phone = input("Nigerian Phone Number (e.g. 08012345678): ").strip()
    if not re.match(r"^0(70|80|81|90|91)[0-9]{8}$", phone):
        return print("Error: Invalid Nigerian phone number.")

    if any(u["email"] == email or u["phone"] == phone for u in users.values()):
        return print("Error: Email or phone number already registered.")

    nin = input("11-Digit NIN: ").strip()
    if not re.match(r"^[0-9]{11}$", nin):
        return print("Error: NIN must be 11 digits.")
    if any(u["nin_hash"] == hash_secret(nin) for u in users.values()):
        return print("Error: NIN already linked to an account.")

    bvn = input("11-Digit BVN (Optional, press Enter to skip): ").strip()
    if bvn and not re.match(r"^[0-9]{11}$", bvn):
        return print("Error: BVN must be 11 digits.")

    address = input("Home Address: ").strip()
    print("Select State (1-37): " + ", ".join(f"{i+1}.{s}" for i, s in enumerate(STATES)))
    state_idx = input("State Number: ").strip()
    if not state_idx.isdigit() or not (1 <= int(state_idx) <= len(STATES)):
        return print("Error: Invalid state selection.")
    state = STATES[int(state_idx) - 1]

    dob = input("Date of Birth (YYYY-MM-DD): ").strip()
    pin = input("Create 4-Digit Transaction PIN: ").strip()
    if not re.match(r"^[0-9]{4}$", pin):
        return print("Error: PIN must be exactly 4 digits.")

    if not verify_otp(phone, "Registration"):
        return

    acct = str(random.randint(1000000000, 9999999999))
    while acct in users:
        acct = str(random.randint(1000000000, 9999999999))

    users[acct] = {
        "full_name": name,
        "email": email,
        "phone": phone,
        "nin_hash": hash_secret(nin),
        "bvn_hash": hash_secret(bvn) if bvn else None,
        "address": address,
        "state": state,
        "dob": dob,
        "pin_hash": hash_secret(pin),
        "balance": 0.0,
        "savings": 0.0,
        "transactions": []
    }
    save_users(users)
    print(f"\nAccount created successfully! Your 10-Digit Account Number is: {acct}")

def authenticate_user(users: dict):
    print("\n--- Sign In to KusumFund ---")
    identifier = input("Enter 10-Digit Account Number or Phone Number: ").strip()
    pin = input("Enter 4-Digit PIN: ").strip()

    acct = identifier if identifier in users else next((k for k, v in users.items() if v["phone"] == identifier), None)
    if not acct or users[acct]["pin_hash"] != hash_secret(pin):
        print("Error: Invalid account/phone number or PIN.")
        return None

    return acct if verify_otp(users[acct]["phone"], "Login") else None

def fund_wallet(users: dict, acct: str, gateway: str, amt: float) -> None:
    user = users[acct]
    save_cut = round(amt * 0.20, 2)
    spendable = round(amt - save_cut, 2)
    user["balance"] += spendable
    user["savings"] += save_cut
    record_tx(user, "DEPOSIT", amt, f"₦{spendable:,.2f} Wallet + ₦{save_cut:,.2f} Auto-Saved (20%) via {gateway}")
    save_users(users)
    print(f"Funded ₦{amt:,.2f}! Auto-saved ₦{save_cut:,.2f} (20%) to KusumSave; ₦{spendable:,.2f} spendable.")

def transfer_funds(users: dict, acct: str, rec_acct: str, amt: float, pin: str) -> None:
    user = users[acct]
    if rec_acct not in users or rec_acct == acct:
        return print("Invalid recipient account.")
    if hash_secret(pin) != user["pin_hash"] or amt <= 0 or amt > user["balance"]:
        return print("Transfer declined (check PIN or spendable balance).")
    user["balance"] -= amt
    users[rec_acct]["balance"] += amt
    record_tx(user, "TRANSFER OUT", amt, f"Sent to {users[rec_acct]['full_name']} ({rec_acct})")
    record_tx(users[rec_acct], "TRANSFER IN", amt, f"Received from {user['full_name']} ({acct})")
    save_users(users)
    print(f"Transferred ₦{amt:,.2f} to {users[rec_acct]['full_name']}.")

def debit_wallet(users: dict, acct: str, amt: float, pin: str, tx_type: str, note: str, to_savings: bool = False) -> None:
    user = users[acct]
    if hash_secret(pin) != user["pin_hash"] or amt <= 0 or amt > user["balance"]:
        return print("Transaction declined (check PIN or spendable balance).")
    user["balance"] -= amt
    if to_savings:
        user["savings"] += amt
    record_tx(user, tx_type, amt, note)
    save_users(users)
    print(f"Success! {tx_type} of ₦{amt:,.2f} completed ({note}).")
