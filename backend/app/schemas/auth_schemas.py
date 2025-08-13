from pydantic import BaseModel, EmailStr, Field
import uuid

from .user_schemas import User  # Import the detailed User schema

# --- Request Schemas ---

class UserLogin(BaseModel):
    """Schema for user login request."""
    email: EmailStr
    password: str

class RefreshTokenRequest(BaseModel):
    """Schema for refresh token request."""
    refresh_token: str

class LogoutRequest(BaseModel):
    """Schema for logout request."""
    refresh_token: str

# --- Response Schemas ---

class Token(BaseModel):
    """Schema for JWT token pair response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class TokenPayload(BaseModel):
    """Schema for the data contained within the JWT payload."""
    sub: uuid.UUID

class LoginResponse(BaseModel):
    """The complete response for a successful login."""
    token: Token
    user: User


