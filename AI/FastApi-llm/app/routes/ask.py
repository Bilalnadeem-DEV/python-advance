
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from openai import (
    APIConnectionError,
    APITimeoutError,
    APIStatusError
)

from app.db.database import get_db
from app.models.ask_history import AskHistory
from app.schemas.ask import AskRequest, AskResponse
from app.services.llm_service import ask_llm

router = APIRouter()
@router.post("/ask", response_model=AskResponse)
def ask(data: AskRequest, db: Session = Depends(get_db)):

    # Step 1: Communicate with the LLM and handle possible errors
    try:
        # Get the generated answer by passing the user's question to the LLM
        answer = ask_llm(data.question)

    # Handle cases where the LLM takes too long to respond
    except APITimeoutError:
        raise HTTPException(
            status_code=504,
            detail="LLM request timed out"
        )

    # Handle cases where the application cannot connect to Ollama
    except APIConnectionError:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to Ollama"
        )

    # Handle API errors returned by the LLM service
    except APIStatusError:
        raise HTTPException(
            status_code=502,
            detail="Ollama returned an API error"
        )

    # Step 2: Prepare a database record using the user's question and LLM answer
    history = AskHistory(
        question=data.question,
        answer=answer
    )

    # Step 3: Save the question and answer in the database
    try:
        # Add the new record to the current database session
        db.add(history)

        # Commit the transaction to permanently save the record
        db.commit()

        # Refresh the object to retrieve updated database values,
        # such as the automatically generated ID and created_at timestamp
        db.refresh(history)

    # Handle database errors during the saving process
    except SQLAlchemyError:

        # Undo the current transaction if something goes wrong
        db.rollback()

        # Return an HTTP 500 error to the client
        raise HTTPException(
            status_code=500,
            detail="Could not save request to database"
        )

    # Step 4: Return the generated answer using the AskResponse schema
    return AskResponse(answer=answer)
