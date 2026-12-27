from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from openai import(
    APITimeoutError,
    APIConnectionError,
    APIStatusError
)

from app.schemas.ask import AskResponse, AskRequest
from app.db.database import get_db
from app.services.llm_service import ask_llm
from app.models.ask_history import AskHistory

router = APIRouter()

@router.post("/ask", response_model=AskResponse)
def ask(data:AskRequest, db:Session = Depends(get_db)):

    # Safe try catch
    try:
        answer = ask_llm(data.question)

    except APITimeoutError:
        raise HTTPException(
            status_code=503,
            detail="Taking too much time to process"
        )
    except APIConnectionError:
        raise HTTPException(
            status_code=504,
            detail="Ollama LLM down"
        )
    except APIStatusError:
        raise HTTPException(
            status_code=505,
            detail="Ollama returned with an error"
        )


    # Store answer into the database
    hiss = AskHistory(
        question = data.question,
        answer = answer
    )

    try:
        db.add(hiss)
        db.commit()
        db.refresh(hiss)

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )

    return AskResponse(
        answer= answer
    )
