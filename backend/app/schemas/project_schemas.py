from pydantic import BaseModel, Field, HttpUrl, ConfigDict, field_serializer
from typing import Optional
from uuid import UUID
from datetime import datetime

from app.models.project import ProjectStatus

# --- Request Schemas ---

class ProjectCreate(BaseModel):
    """Schema for creating a new project. Sent in the request body."""
    name: str = Field(..., min_length=3, max_length=100)
    url: HttpUrl # Pydantic will validate this is a valid URL format

class ProjectUpdate(BaseModel):
    """Schema for updating an existing project. All fields are optional."""
    name: Optional[str] = Field(None, min_length=3, max_length=100)
    url: Optional[HttpUrl] = None
    status: Optional[ProjectStatus] = None

# --- Response Schemas ---

class Project(BaseModel):
    """The core schema for representing a project in API responses."""
    id: UUID
    name: str
    url: str
    status: ProjectStatus

    @field_serializer('status')
    def serialize_status(self, status: ProjectStatus, _info) -> str:
        """Serialize the ProjectStatus enum to its string value."""
        return status.value
    owner_id: UUID
    organization_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
