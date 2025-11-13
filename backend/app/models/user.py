"""User model for storing user authentication information."""
import uuid
from sqlalchemy import Column, String, TypeDecorator
from sqlalchemy.dialects.postgresql import UUID as PostgreSQL_UUID

from app.core.database import Base
from app.models.base import TimestampMixin, ModelUtilsMixin


class GUID(TypeDecorator):
    """
    Platform-independent GUID type.

    Uses PostgreSQL's UUID type, otherwise uses CHAR(36) for other databases.
    """
    impl = String
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(PostgreSQL_UUID(as_uuid=True))
        else:
            return dialect.type_descriptor(String(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        elif dialect.name == 'postgresql':
            return value
        else:
            if isinstance(value, uuid.UUID):
                return str(value)
            return value

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(value)


class User(Base, TimestampMixin, ModelUtilsMixin):
    """
    User model representing authenticated users.

    Attributes:
        id (UUID): Unique identifier for the user (primary key)
        email (str): User's email address (unique, indexed, normalized to lowercase)
        created_at (datetime): Timestamp when user was created
        updated_at (datetime): Timestamp when user was last updated
    """

    __tablename__ = "users"

    id = Column(
        GUID,
        primary_key=True,
        default=uuid.uuid4,
        nullable=False,
        index=True
    )

    email = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
        doc="User's email address, stored in lowercase for normalization"
    )

    def __init__(self, email: str, **kwargs):
        """
        Initialize User with normalized email.

        Args:
            email: User's email address (will be normalized to lowercase)
            **kwargs: Additional fields
        """
        # Normalize email to lowercase for consistent storage and lookups
        normalized_email = email.lower().strip() if email else email
        super().__init__(email=normalized_email, **kwargs)

    @classmethod
    def normalize_email(cls, email: str) -> str:
        """
        Normalize email address to lowercase and strip whitespace.

        Args:
            email: Email address to normalize

        Returns:
            str: Normalized email address

        Example:
            >>> User.normalize_email("Test@Example.COM  ")
            'test@example.com'
        """
        if not email:
            return email
        return email.lower().strip()
