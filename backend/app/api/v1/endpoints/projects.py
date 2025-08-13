import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Any
from uuid import UUID

from app.core.database import get_db
from app.services.project_service import ProjectService
from app.api.v1.dependencies.auth_deps import get_current_active_user
from app.schemas.project_schemas import ProjectCreate, ProjectUpdate, Project as ProjectSchema
from app.schemas.common_schemas import APISuccessResponse
from app.models.user import User as UserModel

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post(
    "/",
    response_model=APISuccessResponse[ProjectSchema],
    status_code=status.HTTP_201_CREATED,
    summary="Create a new project"
)
def create_project(
    project_in: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
) -> Any:
    """
    Creates a new project for the authenticated user's organization.
    - Enforces subscription plan limits via the ProjectService.
    """
    project_service = ProjectService(db)
    try:
        new_project = project_service.create_project(project_create=project_in, user=current_user)
        return APISuccessResponse(data=new_project, message="Project created successfully.")
    except ValueError as e:
        # This error is raised by the service if the user is over their project limit.
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=str(e),
        )

@router.get(
    "/",
    response_model=APISuccessResponse[List[ProjectSchema]],
    summary="List user's projects"
)
def list_projects(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
) -> Any:
    """
    Retrieves a list of all projects associated with the authenticated user's organization.
    """
    project_service = ProjectService(db)
    projects_db = project_service.get_projects_for_user(user=current_user)
    # Manually convert SQLAlchemy models to Pydantic schemas to ensure correct serialization.
    projects_data = [ProjectSchema.model_validate(p) for p in projects_db]
    return APISuccessResponse(data=projects_data)

@router.get(
    "/{project_id}",
    response_model=APISuccessResponse[ProjectSchema],
    summary="Get a specific project"
)
def get_project(
    project_id: UUID,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
) -> Any:
    """
    Retrieves a single project by its ID, ensuring it belongs to the current user's organization.
    """
    project_service = ProjectService(db)
    project = project_service.get_project_by_id(project_id=project_id, user=current_user)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return APISuccessResponse(data=project)

@router.put(
    "/{project_id}",
    response_model=APISuccessResponse[ProjectSchema],
    summary="Update a project"
)
def update_project(
    project_id: UUID,
    project_in: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
) -> Any:
    """
    Updates a project's details, ensuring it belongs to the current user's organization.
    """
    project_service = ProjectService(db)
    updated_project = project_service.update_project(
        project_id=project_id, project_update=project_in, user=current_user
    )
    if not updated_project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return APISuccessResponse(data=updated_project, message="Project updated successfully.")

@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a project"
)
def delete_project(
    project_id: UUID,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
):
    """
    Deletes a project (soft delete), ensuring it belongs to the current user's organization.
    """
    project_service = ProjectService(db)
    success = project_service.delete_project(project_id=project_id, user=current_user)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return
