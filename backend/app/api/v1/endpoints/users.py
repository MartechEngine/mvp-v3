import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Any

from app.core.database import get_db
from app.api.v1.dependencies.auth_deps import get_current_active_user
from app.services.user_profile_service import UserProfileService
from app.schemas.user_schemas import UserProfileUpdate, PasswordUpdate, User as UserSchema
from app.schemas.common_schemas import APISuccessResponse
from app.models.user import User as UserModel

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get(
    "/me",
    response_model=APISuccessResponse[UserSchema],
    summary="Get current user's profile"
)
def get_current_user_profile(
    current_user: UserModel = Depends(get_current_active_user)
) -> Any:
    """
    Retrieves the profile for the currently authenticated user.
    """
    return APISuccessResponse(data=current_user)

@router.put(
    "/me",
    response_model=APISuccessResponse[UserSchema],
    summary="Update current user's profile"
)
def update_current_user_profile(
    profile_in: UserProfileUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
) -> Any:
    """
    Updates the profile information (e.g., full_name) for the authenticated user.
    """
    profile_service = UserProfileService(db)
    updated_user = profile_service.update_profile(user=current_user, profile_update=profile_in)
    return APISuccessResponse(data=updated_user, message="Profile updated successfully.")

@router.put(
    "/me/password",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Change current user's password"
)
def change_current_user_password(
    password_in: PasswordUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
):
    """
    Changes the password for the authenticated user.
    """
    profile_service = UserProfileService(db)
    try:
        profile_service.change_password(user=current_user, password_update=password_in)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
