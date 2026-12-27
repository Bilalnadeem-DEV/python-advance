
from pydantic import BaseModel, Field
from decimal import Decimal
from datetime import datetime


# Deposit and withdrawal request
class WalletOperation(BaseModel):

    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    description: str | None = None


# Wallet balance response
class WalletResponse(BaseModel):

    wallet_id: int
    balance: Decimal
    currency: str


# Transaction response
class TransactionResponse(BaseModel):

    id: int
    transaction_type: str
    amount: Decimal
    balance_after: Decimal
    description: str | None
    created_at: datetime



# Request sent to the AI wallet assistant
class WalletAssistantRequest(BaseModel):

    prompt: str = Field(
        min_length=2,
        max_length=1000
    )
