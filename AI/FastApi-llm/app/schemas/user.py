from pydantic import BaseModel, ConfigDict, EmailStr


# Incoming request for creating a user
class UserCreate(BaseModel):

    name: str
    email: EmailStr
    password: str


# Response returned to the client
class UserResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr