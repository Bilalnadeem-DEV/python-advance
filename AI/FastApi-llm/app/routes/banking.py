
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import update

from decimal import Decimal
import jwt

from app.db.database import get_db

from app.models.wallet import Wallet, WalletTransaction

from app.schemas.banking import (
    WalletOperation,
    WalletResponse,
    TransactionResponse
)

from app.schemas.banking import WalletAssistantRequest
from app.services.wallet_agent_service import run_wallet_assistant

from app.services.auth_service import SECRET_KEY, ALGORITHM


# JWT authentication configuration
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/auth/login"
)


# Get authenticated user's ID from JWT
def get_current_user_id(
    token: str = Depends(oauth2_scheme)
):

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = int(payload["sub"])

        return user_id

    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):

        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )


# All routes in this router require authentication
router = APIRouter(
    dependencies=[
        Depends(get_current_user_id)
    ]
)


# Helper: Get wallet or create a new wallet
def get_or_create_wallet(user_id: int, db: Session):

    wallet = db.query(Wallet).filter(
        Wallet.user_id == user_id
    ).first()

    if wallet:
        return wallet

    wallet = Wallet(
        user_id=user_id,
        balance=Decimal("0.00"),
        currency="PKR"
    )

    try:
        db.add(wallet)
        db.commit()
        db.refresh(wallet)

    except SQLAlchemyError:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not create wallet"
        )

    return wallet


# API 1: Deposit funds
@router.post("/deposit", response_model=WalletResponse)
def deposit_funds(
    data: WalletOperation,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):

    wallet = get_or_create_wallet(user_id, db)

    try:

        # Increase wallet balance
        db.execute(
            update(Wallet)
            .where(Wallet.id == wallet.id)
            .values(
                balance=Wallet.balance + data.amount
            )
        )

        # Get updated wallet balance
        db.refresh(wallet)

        # Create transaction record
        transaction = WalletTransaction(
            wallet_id=wallet.id,
            transaction_type="deposit",
            amount=data.amount,
            balance_after=wallet.balance,
            description=data.description
        )

        db.add(transaction)

        # Save balance and transaction together
        db.commit()

        db.refresh(wallet)

    except SQLAlchemyError:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Deposit failed"
        )

    return WalletResponse(
        wallet_id=wallet.id,
        balance=wallet.balance,
        currency=wallet.currency
    )


# API 2: Withdraw funds
@router.post("/withdraw", response_model=WalletResponse)
def withdraw_funds(
    data: WalletOperation,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):

    wallet = get_or_create_wallet(user_id, db)

    try:

        # Withdraw only if sufficient balance exists
        result = db.execute(
            update(Wallet)
            .where(
                Wallet.id == wallet.id,
                Wallet.balance >= data.amount
            )
            .values(
                balance=Wallet.balance - data.amount
            )
        )

        # Check whether a wallet was updated
        if result.rowcount == 0:

            db.rollback()

            raise HTTPException(
                status_code=400,
                detail="Insufficient funds"
            )

        # Get updated balance
        db.refresh(wallet)

        # Create withdrawal transaction
        transaction = WalletTransaction(
            wallet_id=wallet.id,
            transaction_type="withdrawal",
            amount=data.amount,
            balance_after=wallet.balance,
            description=data.description
        )

        db.add(transaction)

        # Save balance and transaction together
        db.commit()

        db.refresh(wallet)

    except HTTPException:
        raise

    except SQLAlchemyError:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Withdrawal failed"
        )

    return WalletResponse(
        wallet_id=wallet.id,
        balance=wallet.balance,
        currency=wallet.currency
    )


# API 3: Check wallet balance
@router.get("/balance", response_model=WalletResponse)
def get_wallet_balance(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):

    wallet = get_or_create_wallet(user_id, db)

    return WalletResponse(
        wallet_id=wallet.id,
        balance=wallet.balance,
        currency=wallet.currency
    )


# API 4: Get all transactions
@router.get(
    "/transactions",
    response_model=list[TransactionResponse]
)
def get_transactions(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):

    wallet = get_or_create_wallet(user_id, db)

    transactions = db.query(
        WalletTransaction
    ).filter(
        WalletTransaction.wallet_id == wallet.id
    ).order_by(
        WalletTransaction.id.desc()
    ).all()

    return transactions


# API 5: Get a specific transaction
@router.get(
    "/transactions/{transaction_id}",
    response_model=TransactionResponse
)
def get_transaction(
    transaction_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):

    wallet = get_or_create_wallet(user_id, db)

    transaction = db.query(
        WalletTransaction
    ).filter(
        WalletTransaction.id == transaction_id,
        WalletTransaction.wallet_id == wallet.id
    ).first()

    if not transaction:

        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    return transaction



# API 6: AI Wallet Assistant (JWT Protected)
@router.post("/assistant")
def wallet_assistant(
    data: WalletAssistantRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):

    result = run_wallet_assistant(
        prompt=data.prompt,
        user_id=user_id,
        db=db
    )

    return result
