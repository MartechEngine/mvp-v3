import logging
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from uuid import UUID

from app.models.user import User
from app.models.project import Project, ProjectStatus
from app.models.organization import Organization
# TODO: from app.models.plan import Plan # Plan model will be created in Phase 4
from app.schemas.project_schemas import ProjectCreate, ProjectUpdate

logger = logging.getLogger(__name__)

class ProjectService:
    """Service layer for all project-related business logic."""

    def __init__(self, db: Session):
        self.db = db

    def get_project_by_id(self, project_id: UUID, user: User) -> Optional[Project]:
        """
        Retrieves a single project by its ID, ensuring the user belongs to the correct organization.
        """
        return self.db.query(Project).filter(
            Project.id == project_id,
            Project.organization_id == user.memberships[0].organization_id # Tenancy check
        ).first()

    def get_projects_for_user(self, user: User) -> List[Project]:
        """
        Retrieves all active projects for a given user's organization.
        """
        logger.info(f"Attempting to get projects for user: {user.email}")
        if not user.memberships:
            logger.error(f"User {user.email} has no memberships loaded.")
            return []

        organization_id = user.memberships[0].organization_id
        logger.info(f"Querying projects for organization_id: {organization_id}")

        projects = self.db.query(Project).filter(
            Project.organization_id == organization_id,
            Project.status == ProjectStatus.ACTIVE
        ).order_by(Project.created_at.desc()).all()
        
        logger.info(f"Found {len(projects)} projects for organization_id: {organization_id}")
        return projects

    def create_project(self, project_create: ProjectCreate, user: User) -> Project:
        """
        Creates a new project for a user after validating their plan limits.
        
        Args:
            project_create (ProjectCreate): Pydantic schema with new project data.
            user (User): The user creating the project.
            
        Returns:
            Project: The newly created project object.
            
        Raises:
            ValueError: If the user has reached their project limit or has no plan.
        """
        # --- TODO: PLAN ENFORCEMENT LOGIC (PHASE 4) ---
        # The following logic is a placeholder until the Plan model and subscription features are implemented.
        # The final implementation will check the organization's plan to enforce project limits.
        logger.warning(f"Skipping plan enforcement for project creation for user {user.email}. This is a placeholder.")

        # If all checks pass, create the new project.
        project_data = project_create.model_dump()
        # Ensure the URL is a string before saving to the database
        project_data['url'] = str(project_data['url'])

        new_project = Project(
            **project_data,
            owner_id=user.id,
            organization_id=user.memberships[0].organization_id
        )
        
        self.db.add(new_project)
        self.db.commit()
        self.db.refresh(new_project)
        
        logger.info(f"Project '{new_project.name}' created for user {user.email}.")
        return new_project

    def update_project(self, project_id: UUID, project_update: ProjectUpdate, user: User) -> Optional[Project]:
        """
        Updates an existing project, ensuring user ownership.
        """
        project = self.get_project_by_id(project_id, user)
        if not project:
            return None

        update_data = project_update.model_dump(exclude_unset=True)

        # If URL is being updated, ensure it's a string
        if 'url' in update_data and update_data['url'] is not None:
            update_data['url'] = str(update_data['url'])

        for key, value in update_data.items():
            setattr(project, key, value)
            
        self.db.commit()
        self.db.refresh(project)
        
        logger.info(f"Project {project.id} updated by user {user.email}.")
        return project

    def delete_project(self, project_id: UUID, user: User) -> bool:
        """
        Deletes a project by setting its status to PENDING_DELETION (soft delete).
        Ensures the user has ownership.
        """
        project = self.get_project_by_id(project_id, user)
        if not project:
            return False
            
        project.status = ProjectStatus.PENDING_DELETION
        self.db.commit()
        
        logger.info(f"Project {project.id} marked for deletion by user {user.email}.")
        return True
