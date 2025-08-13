from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import Any

from app.core.database import get_db
from app.core.security import create_access_token
from app.services.auth_service import AuthService
from app.schemas.auth_schemas import UserLogin, LoginResponse, Token
from app.schemas.user_schemas import UserCreate, User as UserSchema
from app.schemas.common_schemas import APISuccessResponse

router = APIRouter()

@router.post(
    "/register",
    response_model=APISuccessResponse[UserSchema],
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user"
)
def register_user(
    user_in: UserCreate,
    db: Session = Depends(get_db)
) -> Any:
    """
    Handles user registration.
    - Creates a new user, their initial organization, and their ownership membership.
    - All error handling is managed by the centralized exception handlers.
    """
    auth_service = AuthService(db)
    new_user = auth_service.register_user(user_create=user_in)
    return APISuccessResponse(data=new_user, message="User registered successfully.")

@router.post(
    "/login",
    response_model=APISuccessResponse[LoginResponse],
    summary="User Login"
)
def login_for_access_token(
    login_data: UserLogin,
    db: Session = Depends(get_db)
) -> Any:
    """
    Handles user login and returns JWT tokens.
    """
    auth_service = AuthService(db)
    user = auth_service.authenticate_user(login_data=login_data)

    # Create access and refresh tokens
    access_token = create_access_token(subject=str(user.id))
    # Placeholder for refresh token logic
    refresh_token = "placeholder_for_session_service_integration"

    response_data = LoginResponse(
        token=Token(
            access_token=access_token,
            refresh_token=refresh_token, # This will be replaced by UserSessionService logic
            token_type="bearer"
        ),
        user=UserSchema.model_validate(user)
    )
    
    return APISuccessResponse(data=response_data)
