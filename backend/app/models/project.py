import enum
from sqlalchemy import Column, String, ForeignKey, Enum
from sqlalchemy.orm import relationship

from app.models.base import Base, BaseMixin

class ProjectStatus(str, enum.Enum):
    """Enumeration for the status of a project."""
    ACTIVE = "ACTIVE"
    ARCHIVED = "ARCHIVED"
    PENDING_DELETION = "PENDING_DELETION"

class Project(Base, BaseMixin):
    __tablename__ = 'projects'

    name = Column(String, nullable=False)
    url = Column(String(2048), nullable=False)
    status = Column(Enum(ProjectStatus), nullable=False, default=ProjectStatus.ACTIVE)

    owner_id = Column(ForeignKey('users.id'), nullable=False)
    organization_id = Column(ForeignKey('organizations.id'), nullable=False)

    # Establish the many-to-one relationship from Project -> Organization
    organization = relationship('Organization', back_populates='projects')
    owner = relationship('User')
