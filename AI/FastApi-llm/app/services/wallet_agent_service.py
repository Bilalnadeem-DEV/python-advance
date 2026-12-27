
import json
from decimal import Decimal, InvalidOperation

from openai import OpenAI
from sqlalchemy.orm import Session
from sqlalchemy import update

from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import (
    MODEL,
    OLLAMA_BASE_URL,
    OLLAMA_API_KEY
)

from app.models.wallet import Wallet, WalletTransaction


# Connect to local Ollama
client = OpenAI(
    base_url=OLLAMA_BASE_URL,
    api_key=OLLAMA_API_KEY,
    timeout=60,
    max_retries=0
)


# Tools available to the LLM
TOOLS = [

    {
        "type": "function",
        "function": {
            "name": "deposit_funds",
            "description": "Deposit money into the authenticated user's own wallet.",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {
                        "type": "string",
                        "description": "Amount to deposit, as a decimal string."
                    },
                    "description": {
                        "type": "string",
                        "description": "Reason for the deposit."
                    }
                },
                "required": ["amount", "description"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "withdraw_funds",
            "description": "Withdraw money from the authenticated user's own wallet.",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {
                        "type": "string",
                        "description": "Amount to withdraw, as a decimal string."
                    },
                    "description": {
                        "type": "string",
                        "description": "Reason for the withdrawal."
                    }
                },
                "required": ["amount", "description"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "check_balance",
            "description": "Check the authenticated user's own wallet balance.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]


# Get or create the authenticated user's wallet
def get_wallet(user_id: int, db: Session):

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

    db.add(wallet)
    db.flush()

    return wallet


# Execute the selected tool
def execute_wallet_tool(
    tool_name: str,
    arguments: dict,
    user_id: int,
    db: Session
):

    # IMPORTANT:
    # user_id comes from JWT authentication.
    # It never comes from the LLM arguments.

    try:

        wallet = get_wallet(user_id, db)

        # TOOL 1: Deposit funds
        if tool_name == "deposit_funds":

            amount = Decimal(str(arguments["amount"]))

            if not amount.is_finite() or amount <= 0:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid deposit amount"
                )

            if amount.as_tuple().exponent < -2 or amount > Decimal("9999999999.99"):
                raise HTTPException(
                    status_code=400,
                    detail="Amount must have at most two decimal places and fit the wallet limit"
                )

            # Increase balance
            db.execute(
                update(Wallet)
                .where(Wallet.id == wallet.id)
                .values(balance=Wallet.balance + amount)
            )

            db.refresh(wallet)

            # Record deposit
            transaction = WalletTransaction(
                wallet_id=wallet.id,
                transaction_type="deposit",
                amount=amount,
                balance_after=wallet.balance,
                description=arguments["description"]
            )

            db.add(transaction)
            db.commit()
            db.refresh(wallet)

            return {
                "status": "success",
                "operation": "deposit",
                "amount": str(amount),
                "balance": str(wallet.balance),
                "currency": wallet.currency
            }


        # TOOL 2: Withdraw funds
        elif tool_name == "withdraw_funds":

            amount = Decimal(str(arguments["amount"]))

            if not amount.is_finite() or amount <= 0:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid withdrawal amount"
                )

            if amount.as_tuple().exponent < -2 or amount > Decimal("9999999999.99"):
                raise HTTPException(
                    status_code=400,
                    detail="Amount must have at most two decimal places and fit the wallet limit"
                )

            # Withdraw only if sufficient balance exists
            result = db.execute(
                update(Wallet)
                .where(
                    Wallet.id == wallet.id,
                    Wallet.balance >= amount
                )
                .values(balance=Wallet.balance - amount)
            )

            if result.rowcount == 0:
                db.rollback()

                raise HTTPException(
                    status_code=400,
                    detail="Insufficient funds"
                )

            db.refresh(wallet)

            # Record withdrawal
            transaction = WalletTransaction(
                wallet_id=wallet.id,
                transaction_type="withdrawal",
                amount=amount,
                balance_after=wallet.balance,
                description=arguments["description"]
            )

            db.add(transaction)
            db.commit()
            db.refresh(wallet)

            return {
                "status": "success",
                "operation": "withdrawal",
                "amount": str(amount),
                "balance": str(wallet.balance),
                "currency": wallet.currency
            }


        # TOOL 3: Check balance
        elif tool_name == "check_balance":

            db.commit()

            db.refresh(wallet)

            return {
                "status": "success",
                "balance": str(wallet.balance),
                "currency": wallet.currency
            }

        else:
            raise HTTPException(
                status_code=400,
                detail="Unknown wallet operation"
            )

    except HTTPException:
        raise

    except (InvalidOperation, KeyError, TypeError, ValueError):
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail="Invalid tool arguments"
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Wallet operation failed"
        )


# Main LLM function
def run_wallet_assistant(
    prompt: str,
    user_id: int,
    db: Session
):

    messages = [

        {
            "role": "system",
            "content": """
            You are a wallet assistant.

            You can perform only these operations:
            1. Deposit funds.
            2. Withdraw funds.
            3. Check wallet balance.

            Rules:
            - You can operate ONLY on the authenticated user's own wallet.
            - Never attempt to access another user's wallet.
            - Never ask for or invent a user ID.
            - If someone asks to modify another user's wallet, refuse.
            - Never invent an amount.
            - If the amount is missing or unclear, ask the user to clarify.
            - Never deposit or withdraw without an explicit instruction.
            - Use the appropriate tool for a clear operation.
            - Do not claim an operation succeeded unless the tool confirms it.
            - Currency is PKR.
            """
        },

        {
            "role": "user",
            "content": prompt
        }

    ]

    try:

        # STEP 1: Ask LLM to decide whether a tool is needed
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0
        )

        message = response.choices[0].message

        # No tool selected: return normal LLM response
        if not message.tool_calls:

            return {
                "type": "message",
                "response": message.content
            }

        # Only allow one wallet operation per prompt
        if len(message.tool_calls) != 1:

            return {
                "type": "message",
                "response": "Please request one wallet operation at a time."
            }

        tool_call = message.tool_calls[0]

        tool_name = tool_call.function.name

        arguments = json.loads(
            tool_call.function.arguments
        )

        # STEP 2: Backend executes the tool
        # The authenticated user ID is passed separately.
        result = execute_wallet_tool(
            tool_name=tool_name,
            arguments=arguments,
            user_id=user_id,
            db=db
        )

        # STEP 3: Give tool result back to LLM
        messages.append(
            message.model_dump(exclude_none=True)
        )

        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": json.dumps(result)
        })

        # STEP 4: LLM generates final response
        final_response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0
        )

        return {
            "type": "tool_execution",
            "operation": tool_name,
            "result": result,
            "response": final_response.choices[0].message.content
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Wallet AI assistant is unavailable"
        )
