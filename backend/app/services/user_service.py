"""User service for database operations."""
from typing import Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.models.user import User


class UserService:
    """Service class for User database operations."""

    @staticmethod
    def create_user(db: Session, email: str) -> Optional[User]:
        """
        Create a new user with the given email.

        Args:
            db: Database session
            email: User's email address (will be normalized)

        Returns:
            User: Created user object, or None if user already exists

        Raises:
            SQLAlchemyError: If a database error occurs
        """
        try:
            # Email normalization is handled by User.__init__
            user = User(email=email)
            db.add(user)
            db.commit()
            db.refresh(user)
            return user
        except IntegrityError:
            # User with this email already exists
            db.rollback()
            return None
        except SQLAlchemyError as e:
            db.rollback()
            raise e

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """
        Retrieve a user by email address.

        Args:
            db: Database session
            email: User's email address (will be normalized for lookup)

        Returns:
            User: User object if found, None otherwise
        """
        normalized_email = User.normalize_email(email)
        return db.query(User).filter(User.email == normalized_email).first()

    @staticmethod
    def get_user_by_id(db: Session, user_id: UUID) -> Optional[User]:
        """
        Retrieve a user by ID.

        Args:
            db: Database session
            user_id: User's unique identifier

        Returns:
            User: User object if found, None otherwise
        """
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_or_create_user(db: Session, email: str) -> tuple[User, bool]:
        """
        Get existing user or create a new one if not found.

        This method implements the behavior described in US 2.2 AC 2:
        the system proceeds without revealing pre-existing user status.

        Args:
            db: Database session
            email: User's email address

        Returns:
            tuple: (User object, created flag)
                - User: The existing or newly created user
                - bool: True if user was created, False if already existed

        Raises:
            SQLAlchemyError: If a database error occurs
        """
        # Try to get existing user
        user = UserService.get_user_by_email(db, email)

        if user:
            return user, False

        # User doesn't exist, create new one
        try:
            user = User(email=email)
            db.add(user)
            db.commit()
            db.refresh(user)
            return user, True
        except IntegrityError:
            # Race condition: user was created between check and insert
            db.rollback()
            user = UserService.get_user_by_email(db, email)
            if user:
                return user, False
            raise  # If still not found, re-raise the error
        except SQLAlchemyError as e:
            db.rollback()
            raise e

    @staticmethod
    def user_exists(db: Session, email: str) -> bool:
        """
        Check if a user with the given email exists.

        Args:
            db: Database session
            email: User's email address

        Returns:
            bool: True if user exists, False otherwise
        """
        normalized_email = User.normalize_email(email)
        return db.query(User).filter(User.email == normalized_email).first() is not None

    @staticmethod
    def count_users(db: Session) -> int:
        """
        Count total number of users.

        Args:
            db: Database session

        Returns:
            int: Total number of users
        """
        return db.query(User).count()
