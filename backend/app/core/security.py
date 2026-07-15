"""
Security utilities: AES encryption for credentials, JWT tokens, password hashing
"""
import base64
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional
import structlog

from app.core.config import get_settings

log = structlog.get_logger()
settings = get_settings()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def _derive_key(master_key: str) -> bytes:
    """Derive a 32-byte AES key from the master secret."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=b"gst_monitor_salt_v1",
        iterations=100_000,
    )
    return kdf.derive(master_key.encode())


def encrypt_password(plaintext: str) -> str:
    """AES-256-GCM encrypt a client portal password. Returns base64 ciphertext."""
    key = _derive_key(settings.ENCRYPTION_KEY)
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    ct = aesgcm.encrypt(nonce, plaintext.encode(), None)
    return base64.b64encode(nonce + ct).decode()


def decrypt_password(ciphertext: str) -> str:
    """Decrypt an AES-256-GCM encrypted client portal password."""
    key = _derive_key(settings.ENCRYPTION_KEY)
    aesgcm = AESGCM(key)
    raw = base64.b64decode(ciphertext.encode())
    nonce, ct = raw[:12], raw[12:]
    return aesgcm.decrypt(nonce, ct, None).decode()


def hash_user_password(password: str) -> str:
    """Bcrypt hash for system user passwords."""
    return pwd_context.hash(password)


def verify_user_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode["exp"] = expire
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    except JWTError:
        return None
