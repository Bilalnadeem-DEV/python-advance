import os
import hashlib
import jwt

from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from pwdlib import PasswordHash


# Load environment variables
load_dotenv()

# Password hashing configuration
password_hash = PasswordHash.recommended()

# JWT configuration
SECRET_KEY = os.getenv("JWT_SECRET_KEY")

if not SECRET_KEY:
    raise ValueError("JWT_SECRET_KEY is missing from .env")

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 30


# Hash password before saving it
def hash_password(password: str):

    return password_hash.hash(password)


# Verify entered password against stored hash
def verify_password(password: str, hashed_password: str):

    return password_hash.verify(password, hashed_password)


# Generate JWT access token
def create_access_token(user_id: int):

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "exp": expire
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token


# Return the expiration datetime
def get_token_expiry():

    return datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )


# Hash JWT before storing it in the database
def hash_access_token(token: str):

    return hashlib.sha256(token.encode("utf-8")).hexdigest()