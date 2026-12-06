# KusumFund — Automated Micro-Savings & Digital Wallet CLI

A modular **Python 3 Command-Line Interface (CLI)** application that simulates a Nigerian digital wallet and automated micro-savings system. **KusumFund** helps students and everyday earners build consistent saving habits by automatically splitting incoming deposits between spendable cash and a savings vault.

---

## The Problem It Solves
Many students and young earners in Nigeria struggle to save consistently because incoming funds sit in a single balance and get spent impulsively before rent, school fees, or business restocking.

**KusumFund addresses this through:**
- **Automated 80/20 Savings Split:** Every deposit funded via simulated **Paystack** or **Flutterwave** options automatically moves **20% into the `KusumSave` vault** while keeping **80% in the `Spendable Wallet`**.
- **Nigerian KYC & Credential Security:** Validates Nigerian phone prefixes (`070/080/081/090/091`), email formatting, state selection (all 36 states + FCT), and 11-digit NIN/BVN uniqueness, securing PINs and NINs with **SHA-256 hashing**.
- **Two-Factor OTP Verification:** Integrates the **Termii SMS API** (`https://termii.com`) to send 6-digit OTPs to Nigerian phone numbers on registration and sign-in, with an automatic Sandbox OTP fallback for offline or local testing.
- **Persistent JSON Ledger:** Saves user accounts, wallet/savings balances, and timestamped transaction histories (`DEPOSIT`, `TRANSFER OUT`, `TRANSFER IN`, `WITHDRAWAL`, `SAVINGS`, `AIRTIME/DATA`) locally in JSON format.

---

## Project Structure

```text
kusumfund/
├── main.py          # CLI entry point, dashboard display & menu routing
├── services.py      # Core logic (KYC registration, login, 80/20 auto-save, transfers, bills)
├── security.py      # SHA-256 hashing & Termii SMS / Sandbox OTP verification
├── storage.py       # JSON file persistence & timestamped transaction logging
├── .gitignore       # Ignores local user data (*.json) and Python cache files
└── README.md        # Project documentation
```

---

## How to Run

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd kusumfund
   ```

2. **Run the CLI app (requires Python 3.10+ — standard library only, no extra packages needed):**
   ```bash
   python3 main.py
   ```

3. *(Optional)* **Enable Live Nigerian SMS OTP via Termii:**
   ```bash
   export TERMII_API_KEY="your_termii_api_key"
   python3 main.py
   ```
   *(If `TERMII_API_KEY` is not set, the CLI automatically runs in Sandbox OTP mode so reviewers can test registration and login immediately.)*
