from sqlalchemy import Column, Enum, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import Base, BaseMixin
from app.models.enums import MemberRole  # Import from our shared enums module

class ProjectMembership(Base, BaseMixin):
    __tablename__ = 'project_memberships'
    
    user_id = Column(ForeignKey('users.id'), primary_key=True)
    project_id = Column(ForeignKey('projects.id'), primary_key=True)
    
    # Using shared MemberRole enum for consistency
    role = Column(Enum(MemberRole), nullable=False, default=MemberRole.MEMBER)
    
    user = relationship('User')
    project = relationship('Project')
