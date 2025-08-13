import enum

class MemberRole(str, enum.Enum):
    """Enumeration for member roles in organizations and projects."""
    OWNER = "OWNER"
    ADMIN = "ADMIN"
    MEMBER = "MEMBER"
