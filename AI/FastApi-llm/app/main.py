from fastapi import FastAPI

from app.db.database import Base, engine

# Import models so SQLAlchemy registers their tables
from app.models.user import User
from app.models.user_token import UserToken
from app.models.ask_history import AskHistory

from app.routes.auth import router as auth_router
from app.routes.user import router as users_router
from app.routes.ask import router as ask_router
from app.routes.banking import router as banking_router


app = FastAPI()


# Create database tables
Base.metadata.create_all(bind=engine)


# Register API routes
app.include_router(
    auth_router,
    prefix="/api/auth",
    tags=["Authentication"]
)

app.include_router(
    users_router,
    prefix="/api/users",
    tags=["Users"]
)

app.include_router(
    ask_router,
    prefix="/api",
    tags=["Ask"]
)

app.include_router(
    banking_router,
    prefix="/api/banking",
    tags=["Banking"]
)