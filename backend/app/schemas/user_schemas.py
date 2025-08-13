from pydantic import BaseModel, EmailStr, Field, ConfigDict, field_validator
from typing import Optional, List
from uuid import UUID
import re

from app.models.membership import MemberRole # Import the enum from the model

# --- Base Schemas ---

class UserBase(BaseModel):
    email: EmailStr
    full_name: str

class OrganizationBase(BaseModel):
    name: str

# --- Request Schemas ---

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)
    organization_name: str = Field(..., min_length=2, description="The name of the user's initial organization.")

# --- Response Schemas ---

class User(UserBase):
    """Schema for a standard user profile response."""
    id: UUID
    is_active: bool
    is_verified: bool

    model_config = ConfigDict(from_attributes=True)


class Organization(OrganizationBase):
    """Represents an organization in API responses."""
    id: UUID
    owner_id: UUID

    model_config = ConfigDict(from_attributes=True)


class Membership(BaseModel):
    """Represents a user's membership within an organization."""
    role: MemberRole
    organization: Organization
    
    model_config = ConfigDict(from_attributes=True)

class UserWithMemberships(User):
    """A comprehensive user model including their organizational memberships."""
    memberships: List[Membership] = []

# --- New Request Schemas for Profile Management ---

class UserProfileUpdate(BaseModel):
    """Schema for updating a user's public profile information."""
    full_name: Optional[str] = Field(None, min_length=2, max_length=100)

class PasswordUpdate(BaseModel):
    """Schema for a password change request."""
    current_password: str
    new_password: str = Field(..., min_length=8, description="Password must be at least 8 characters.")

    @field_validator('new_password')
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        """Validate password meets security requirements."""
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one digit')
        # Example for special character: add more as needed
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one special character')
        return v
