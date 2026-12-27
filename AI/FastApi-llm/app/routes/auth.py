from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.db.database import get_db

from app.models.user import User
from app.models.user_token import UserToken

from app.schemas.auth import LoginRequest, TokenResponse

from app.services.auth_service import (
    verify_password,
    create_access_token,
    get_token_expiry,
    hash_access_token
)


router = APIRouter()


from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.db.database import get_db

from app.models.user import User
from app.models.user_token import UserToken

from app.schemas.auth import TokenResponse

from app.services.auth_service import (
    verify_password,
    create_access_token,
    get_token_expiry,
    hash_access_token
)

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
def login(
    data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    # STEP 1: Find user using email
    # Swagger sends the email in the username field
    user = db.query(User).filter(
        User.email == data.username
    ).first()

    # STEP 2: Check whether user exists
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    # STEP 3: Verify entered password
    if not verify_password(
        data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    # STEP 4: Generate JWT access token
    token = create_access_token(user.id)

    # STEP 5: Calculate token expiration
    expiry = get_token_expiry()

    # STEP 6: Hash token before database storage
    token_hash = hash_access_token(token)

    # STEP 7: Create token database record
    token_record = UserToken(
        user_id=user.id,
        access_token_hash=token_hash,
        expires_at=expiry
    )

    try:
        db.add(token_record)
        db.commit()

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not save access token"
        )

    # STEP 8: Return original JWT to Swagger
    return TokenResponse(
        access_token=token,
        token_type="bearer"
    )
