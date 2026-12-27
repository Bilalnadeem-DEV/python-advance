from fastapi import FastAPI
from app.db.database import Base, engine
from app.models.ask_history import AskHistory
from app.routes.ask import router as ask_router


app = FastAPI()


# Create database tables
Base.metadata.create_all(bind=engine)

app.include_router(
    ask_router,
    prefix="/api",
    tags=["Ask"]
)
