import hashlib

# Converts a plain-text PIN into a secure SHA-256 hash before saving to the database
def hash_pin(pin: str) -> str:
    return hashlib.sha256(pin.encode()).hexdigest()

# Checks if an entered PIN matches the saved hash
def verify_pin(plain_pin: str, hashed_pin: str) -> bool:
    return hash_pin(plain_pin) == hashed_pin
