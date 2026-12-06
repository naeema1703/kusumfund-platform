from storage import load_users
from services import register_user, authenticate_user, fund_wallet, transfer_funds, debit_wallet

def dashboard(users: dict, acct: str) -> None:
    while True:
        user = users[acct]
        print(f"\n==========================================")
        print(f" KusumFund | {user['full_name']} ({user['state']})")
        print(f" Acct No: {acct} | Phone: {user['phone']}")
        print(f" Spendable Wallet: ₦{user['balance']:,.2f} | KusumSave (20% Auto): ₦{user['savings']:,.2f}")
        print(f"==========================================")
        print("1. Fund Wallet (Paystack / Flutterwave — Auto-Saves 20%)")
        print("2. Transfer to KusumFund User")
        print("3. Withdraw to External Bank")
        print("4. Extra Deposit to KusumSave Vault")
        print("5. Buy Airtime & Data")
        print("6. View Transaction History")
        print("7. Sign Out")

        choice = input("Choose an option (1-7): ").strip()
        try:
            if choice == "1":
                gw = "Paystack" if input("Gateway (1. Paystack  2. Flutterwave): ").strip() == "1" else "Flutterwave"
                amt = float(input("Amount to fund (₦): "))
                if amt > 0:
                    fund_wallet(users, acct, gw, amt)
            elif choice == "2":
                rec = input("Recipient 10-Digit Account Number: ").strip()
                amt = float(input("Amount to transfer (₦): "))
                pin = input("Confirm 4-Digit PIN: ").strip()
                transfer_funds(users, acct, rec, amt, pin)
            elif choice == "3":
                bank = input("Destination Bank & Account Number: ").strip()
                amt = float(input("Amount to withdraw (₦): "))
                pin = input("Confirm 4-Digit PIN: ").strip()
                debit_wallet(users, acct, amt, pin, "WITHDRAWAL", f"To {bank}")
            elif choice == "4":
                amt = float(input("Amount to move to KusumSave (₦): "))
                pin = input("Confirm 4-Digit PIN: ").strip()
                debit_wallet(users, acct, amt, pin, "SAVINGS", "Manual transfer to KusumSave Vault", to_savings=True)
            elif choice == "5":
                btype = "Airtime" if input("1. Airtime  2. Data: ").strip() == "1" else "Data"
                target = input("Phone Number: ").strip()
                amt = float(input("Amount (₦): "))
                pin = input("Confirm 4-Digit PIN: ").strip()
                debit_wallet(users, acct, amt, pin, btype.upper(), f"{btype} for {target}")
            elif choice == "6":
                print("\n--- Transaction History ---")
                if not user["transactions"]:
                    print("No transactions yet.")
                for tx in user["transactions"]:
                    print(f"[{tx['time']}] {tx['type']}: ₦{tx['amount']:,.2f} — {tx['note']}")
            elif choice == "7":
                print("Signed out safely.")
                break
        except ValueError:
            print("Error: Please enter a valid numeric amount.")

def main():
    users = load_users()
    while True:
        print("\n=== Welcome to KusumFund — Smart Savings & Digital Wallet ===")
        print("1. Open Verified Account (KYC)")
        print("2. Sign In")
        print("3. Exit")
        choice = input("Select option: ").strip()
        if choice == "1":
            register_user(users)
        elif choice == "2":
            acct = authenticate_user(users)
            if acct:
                dashboard(users, acct)
        elif choice == "3":
            print("Thank you for using KusumFund.")
            break

if __name__ == "__main__":
    main()
