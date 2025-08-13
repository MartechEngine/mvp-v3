import logging
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.security import get_password_hash, verify_password
from app.core.exceptions import EmailAlreadyExistsError, InvalidCredentialsError
from app.models.user import User
from app.models.organization import Organization
from app.models.membership import Membership, MemberRole
from app.schemas.auth_schemas import UserLogin
from app.schemas.user_schemas import UserCreate

logger = logging.getLogger(__name__)

class AuthService:
    """
    Service layer for all authentication-related business logic.
    """

    def __init__(self, db: Session):
        """
        Initialize the AuthService with a database session.
        """
        self.db = db

    def register_user(self, user_create: UserCreate) -> User:
        """
        Registers a new user and their initial organization in a single atomic transaction.
        """
        try:
            hashed_password = get_password_hash(user_create.password)
            new_user = User(
                email=user_create.email.lower(),
                hashed_password=hashed_password,
                full_name=user_create.full_name,
                is_verified=True,  # Defer email verification
            )
            self.db.add(new_user)
            self.db.flush()

            new_organization = Organization(
                name=user_create.organization_name,
                owner_id=new_user.id,
            )
            self.db.add(new_organization)
            self.db.flush()

            new_membership = Membership(
                user_id=new_user.id,
                organization_id=new_organization.id,
                role=MemberRole.OWNER,
            )
            self.db.add(new_membership)

            self.db.commit()
            self.db.refresh(new_user)
            return new_user

        except IntegrityError as e:
            logger.warning(f"Registration failed for email {user_create.email}: {e}")
            self.db.rollback()
            if 'users_email_key' in str(e.orig) or 'UNIQUE constraint failed: users.email' in str(e.orig):
                raise EmailAlreadyExistsError("An account with this email address already exists.")
            else:
                raise
        except Exception as e:
            logger.error(f"An unexpected error occurred during user registration: {e}")
            self.db.rollback()
            raise

    def authenticate_user(self, login_data: UserLogin) -> User:
        """
        Authenticates a user based on email and password.
        """
        normalized_email = login_data.email.lower()
        user = self.db.query(User).filter(User.email == normalized_email).first()

        if not user or not verify_password(login_data.password, user.hashed_password):
            logger.warning(f"Authentication failed for email: {normalized_email}")
            raise InvalidCredentialsError("Incorrect email or password.")

        return user
