
from datetime import datetime, timezone
from sqlalchemy import Integer, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from app.db.database import Base


# AskHistory represents the ask_history table in the database
class AskHistory(Base):

    # Define the actual database table name
    __tablename__ = "ask_history"

    # Primary key: uniquely identifies each record
    id: Mapped[int] = mapped_column(
        Integer,          # Column data type: Integer
        primary_key=True, # Makes this column the primary key
        index=True        # Creates an index for faster lookups
    )

    # Stores the user's question
    question: Mapped[str] = mapped_column(
        Text,              # Text supports longer strings
        nullable=False     # Question cannot be NULL
    )

    # Stores the LLM-generated answer
    answer: Mapped[str] = mapped_column(
        Text,              # Text supports longer answers
        nullable=False     # Answer cannot be NULL
    )

    # Stores when the question-answer record was created
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),  # Store timezone-aware datetime
        default=lambda: datetime.now(timezone.utc)  # Default to current UTC time
    )
