import logging
from sqlalchemy.orm import Session

from app.core.security import get_password_hash, verify_password
from app.models.user import User
from app.schemas.user_schemas import UserProfileUpdate, PasswordUpdate

logger = logging.getLogger(__name__)

class UserProfileService:
    """Service layer for user profile and account management."""

    def __init__(self, db: Session):
        self.db = db

    def update_profile(self, *, user: User, profile_update: UserProfileUpdate) -> User:
        """
        Updates a user's profile information.
        """
        update_data = profile_update.model_dump(exclude_unset=True)
        
        if "full_name" in update_data and update_data["full_name"]:
            user.full_name = update_data["full_name"]
            
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        logger.info(f"User profile for {user.email} updated.")
        return user

    def change_password(self, *, user: User, password_update: PasswordUpdate):
        """
        Changes a user's password after verifying their current password.
        Raises ValueError on failure.
        """
        if not verify_password(password_update.current_password, user.hashed_password):
            logger.warning(f"Incorrect password attempt for user {user.email}.")
            raise ValueError("The current password you entered is incorrect.")
            
        if verify_password(password_update.new_password, user.hashed_password):
            raise ValueError("The new password cannot be the same as your current password.")

        user.hashed_password = get_password_hash(password_update.new_password)
        self.db.add(user)
        self.db.commit()
        
        logger.info(f"Password changed for user {user.email}.")
        # In a real app, you would also invalidate all other user sessions/refresh tokens here.
