"""
Script to clean up test users and their related entities.
This script uses SQLAlchemy ORM to properly handle foreign key constraints.
"""
import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add the app directory to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))

# Import models
from app.models.user import User
from app.models.organization import Organization
from app.models.membership import Membership
from app.models.project import Project

# Create database connection
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://martech_user:secure_password@postgres:5432/martechengine_dev")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
db = SessionLocal()

# Test user emails to delete
TEST_EMAILS = ['test@example.com', 'tabish@example.com', 'tabish1@example.com', 'testuser@example.com']

try:
    # Get user IDs
    users = db.query(User).filter(User.email.in_(TEST_EMAILS)).all()
    user_ids = [user.id for user in users]
    
    if not user_ids:
        print("No test users found.")
        sys.exit(0)
    
    print(f"Found {len(user_ids)} test users to delete.")
    
    # Delete projects owned by these users
    projects = db.query(Project).filter(Project.owner_id.in_(user_ids)).all()
    project_ids = [project.id for project in projects]
    print(f"Found {len(project_ids)} projects to delete.")
    
    for project in projects:
        print(f"Deleting project: {project.name} (ID: {project.id})")
        db.delete(project)
    
    # Delete memberships for these users
    memberships = db.query(Membership).filter(Membership.user_id.in_(user_ids)).all()
    print(f"Found {len(memberships)} memberships to delete.")
    
    for membership in memberships:
        print(f"Deleting membership: User {membership.user_id} in Organization {membership.organization_id}")
        db.delete(membership)
    
    # Delete organizations owned by these users
    organizations = db.query(Organization).filter(Organization.owner_id.in_(user_ids)).all()
    print(f"Found {len(organizations)} organizations to delete.")
    
    for organization in organizations:
        print(f"Deleting organization: {organization.name} (ID: {organization.id})")
        db.delete(organization)
    
    # Delete the users
    for user in users:
        print(f"Deleting user: {user.email} (ID: {user.id})")
        db.delete(user)
    
    # Commit all changes
    db.commit()
    print("Successfully deleted all test users and their related entities.")
    
except Exception as e:
    db.rollback()
    print(f"Error: {e}")
    sys.exit(1)
finally:
    db.close()
