from pydantic import BaseModel, ConfigDict


class AskRequest(BaseModel):
    question: str

class AskResponse(BaseModel):
    answer: str