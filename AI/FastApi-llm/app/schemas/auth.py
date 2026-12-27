from pydantic import BaseModel, EmailStr


# Data received from the client
class LoginRequest(BaseModel):

    email: EmailStr
    password: str


# Data returned to the client
class TokenResponse(BaseModel):

    access_token: str
    token_type: str