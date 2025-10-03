import base64
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

SALT_SIZE = 16
KEY_ITERATIONS = 480000  # Recommended value for PBKDF2

def derive_key(password: bytes, salt: bytes) -> bytes:
    """
    Derives a key from a password using PBKDF2.
    """
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=KEY_ITERATIONS,
    )
    return base64.urlsafe_b64encode(kdf.derive(password))

def generate_salt() -> bytes:
    """
    Generates a new random salt.
    """
    return os.urandom(SALT_SIZE)

def encrypt(data: bytes, password: str) -> tuple[bytes, bytes]:
    """
    Encrypts data with a password.

    Returns a tuple containing the salt and the encrypted data.
    """
    salt = generate_salt()
    key = derive_key(password.encode(), salt)
    f = Fernet(key)
    encrypted_data = f.encrypt(data)
    return salt, encrypted_data

def decrypt(encrypted_data: bytes, password: str, salt: bytes) -> bytes:
    """
    Decrypts data with a password and salt.
    """
    key = derive_key(password.encode(), salt)
    f = Fernet(key)
    return f.decrypt(encrypted_data)