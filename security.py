import hashlib
import json
import os
import random
import urllib.request

def hash_secret(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()

def verify_otp(phone: str, context: str) -> bool:
    otp = str(random.randint(100000, 999999))
    intl_phone = "234" + phone[1:]
    api_key = os.getenv("TERMII_API_KEY")

    if api_key:
        payload = json.dumps({
            "to": intl_phone,
            "from": "KusumFund",
            "sms": f"Your KusumFund {context} OTP is {otp}. Do not share this code.",
            "type": "plain",
            "channel": "generic",
            "api_key": api_key
        }).encode("utf-8")
        req = urllib.request.Request(
            "https://termii.com",
            data=payload,
            headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as res:
                if res.status == 200:
                    print(f"\nA 6-digit OTP has been sent via SMS to +{intl_phone}.")
                else:
                    print(f"\n[SANDBOX OTP -> +{intl_phone}]: {otp}")
        except Exception:
            print(f"\n[SANDBOX OTP -> +{intl_phone}]: {otp}")
    else:
        print(f"\n[SANDBOX OTP -> +{intl_phone}]: {otp}")

    entered = input("Enter the 6-digit OTP: ").strip()
    if entered != otp:
        print("Invalid OTP. Verification failed.")
        return False
    return True
