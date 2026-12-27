
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

import jwt

from app.db.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse
from app.services.auth_service import hash_password
import os

from app.services.auth_service import (
    hash_password,
    SECRET_KEY,
    ALGORITHM
)

from app.services.llm_service import ask_llm


router = APIRouter()

# JWT configuration
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"


# API 1: Create a new user
@router.post("/", response_model=UserResponse, status_code=201)
def create_user(data: UserCreate, db: Session = Depends(get_db)):

    # Hash password
    hashed_password = hash_password(data.password)

    # Create user object
    user = User(
        name=data.name,
        email=data.email,
        password_hash=hashed_password
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email already exists"
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not create user"
        )

    return user


# API 2: Get all users
@router.get("/", response_model=list[UserResponse])
def get_users(db: Session = Depends(get_db)):

    try:
        users = db.query(User).all()

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve users"
        )

    return users


# API 3: Get logged-in user's profile (JWT Protected)
@router.get("/profile", response_model=UserResponse)
def get_user_profile(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):

    try:
        # Decode JWT token
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        # Extract user ID
        user_id = int(payload["sub"])

    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    try:
        # Find authenticated user in database
        user = db.query(User).filter(User.id == user_id).first()

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve user profile"
        )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return user



# API 4: Generate AI profile summary (JWT Protected)
@router.get("/{user_id}/ai-profile")
def generate_ai_profile(
    user_id: int,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):

    # STEP 1: Decode JWT token
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        # Get logged-in user's ID from JWT
        logged_in_user_id = int(payload["sub"])

    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    # STEP 2: Authorization check
    # User can only access their own profile
    if user_id != logged_in_user_id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to access this user's profile"
        )

    # STEP 3: Get user from database
    try:
        user = db.query(User).filter(
            User.id == user_id
        ).first()

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve user"
        )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # STEP 4: Prepare information for LLM
    prompt = f"""
    Generate a short and friendly user profile summary.

    User Name: {user.name}
    User Email: {user.email}

    Write a short summary about this user.
    Do not invent any additional personal information.
    """

    # STEP 5: Ask local Ollama LLM
    try:
        ai_summary = ask_llm(prompt)

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="AI service is currently unavailable"
        )

    # STEP 6: Return AI-generated summary
    return {
        "user_id": user.id,
        "name": user.name,
        "ai_summary": ai_summary
    }
