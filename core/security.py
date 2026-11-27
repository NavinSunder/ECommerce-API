from pwdlib import PasswordHash
import jwt
from datetime import datetime, timedelta, timezone
from core.config import config
from uuid import uuid4

password_hash = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hash.hash(password)

def verify_password(base_password: str, hash_password: str) -> bool:
    return password_hash.verify(base_password, hash_password)

# to generate a jwt access token
def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    # the access token should expire right from its time created to its next window time alloted
    expire = datetime.now(timezone.utc) + timedelta(minutes=config.ACCESS_TOKEN_EXPIRE_IN_MINUTES)

    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, config.JWT_SECRET_KEY, algorithm=config.JWT_ALGORITHM)

    return encoded_jwt

# refresh token implementation
def create_refresh_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=config.REFRESH_TOKEN_EXPIRE_DAYS)

    to_encode.update({"exp": expire, "type": "refresh", "refresh_id": str(uuid4())})
    refresh_encoded_jwt = jwt.encode(to_encode, config.JWT_SECRET_KEY, algorithm=config.JWT_ALGORITHM)

    return refresh_encoded_jwt

def decode_token(token: str, expected_type: str) -> dict:
    try:
        payload = jwt.decode(token, config.JWT_SECRET_KEY, algorithms=[config.JWT_ALGORITHM])
        
    except jwt.InvalidTokenError as error:
        raise ValueError("Invalid or expired token") from error

    if not payload.get("sub"):
        raise ValueError("Invalid token: missing subject")

    if payload.get("type") != expected_type:
        raise ValueError("Invalid token type")

    return payload


def decode_access_key(token: str) -> dict:
    return decode_token(token, "access")


def decode_refresh_token(token: str) -> dict:
    return decode_token(token, "refresh")

