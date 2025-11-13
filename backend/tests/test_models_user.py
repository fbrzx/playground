"""Tests for User model."""
import pytest
import uuid
from datetime import datetime
from sqlalchemy.exc import IntegrityError

from app.models.user import User


class TestUserModel:
    """Test suite for User model."""

    def test_create_user_with_email(self, db_session):
        """Test creating a user with a valid email."""
        email = "test@example.com"
        user = User(email=email)
        db_session.add(user)
        db_session.commit()

        assert user.id is not None
        assert isinstance(user.id, uuid.UUID)
        assert user.email == email.lower()
        assert isinstance(user.created_at, datetime)
        assert isinstance(user.updated_at, datetime)

    def test_email_normalization_lowercase(self, db_session):
        """Test that email is normalized to lowercase (AC 1 of US 2.2)."""
        email = "Test@Example.COM"
        user = User(email=email)
        db_session.add(user)
        db_session.commit()

        assert user.email == "test@example.com"

    def test_email_normalization_whitespace(self, db_session):
        """Test that email whitespace is stripped."""
        email = "  test@example.com  "
        user = User(email=email)
        db_session.add(user)
        db_session.commit()

        assert user.email == "test@example.com"

    def test_email_normalization_mixed(self, db_session):
        """Test email normalization with mixed case and whitespace."""
        email = "  TeSt@ExAmPlE.CoM  "
        user = User(email=email)
        db_session.add(user)
        db_session.commit()

        assert user.email == "test@example.com"

    def test_unique_email_constraint(self, db_session):
        """Test that email must be unique."""
        email = "test@example.com"

        # Create first user
        user1 = User(email=email)
        db_session.add(user1)
        db_session.commit()

        # Attempt to create second user with same email
        user2 = User(email=email)
        db_session.add(user2)

        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_unique_email_case_insensitive(self, db_session):
        """Test that email uniqueness is case-insensitive."""
        # Create first user with lowercase email
        user1 = User(email="test@example.com")
        db_session.add(user1)
        db_session.commit()

        # Attempt to create second user with uppercase email
        user2 = User(email="TEST@EXAMPLE.COM")
        db_session.add(user2)

        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_user_id_is_uuid(self, db_session):
        """Test that user ID is a valid UUID."""
        user = User(email="test@example.com")
        db_session.add(user)
        db_session.commit()

        assert isinstance(user.id, uuid.UUID)
        # Verify it's a valid UUID string
        assert str(user.id) == str(uuid.UUID(str(user.id)))

    def test_user_timestamps(self, db_session):
        """Test that created_at and updated_at are set correctly."""
        user = User(email="test@example.com")
        db_session.add(user)
        db_session.commit()

        assert user.created_at is not None
        assert user.updated_at is not None
        assert isinstance(user.created_at, datetime)
        assert isinstance(user.updated_at, datetime)

    def test_normalize_email_classmethod(self):
        """Test the normalize_email class method."""
        assert User.normalize_email("Test@Example.COM") == "test@example.com"
        assert User.normalize_email("  test@example.com  ") == "test@example.com"
        assert User.normalize_email("TEST@EXAMPLE.COM") == "test@example.com"

    def test_normalize_email_with_none(self):
        """Test normalize_email with None input."""
        assert User.normalize_email(None) is None

    def test_normalize_email_with_empty_string(self):
        """Test normalize_email with empty string."""
        assert User.normalize_email("") == ""

    def test_to_dict_method(self, db_session):
        """Test the to_dict utility method."""
        user = User(email="test@example.com")
        db_session.add(user)
        db_session.commit()

        user_dict = user.to_dict()

        assert isinstance(user_dict, dict)
        assert user_dict["email"] == "test@example.com"
        assert user_dict["id"] == user.id
        assert user_dict["created_at"] == user.created_at
        assert user_dict["updated_at"] == user.updated_at

    def test_repr_method(self, db_session):
        """Test the __repr__ method."""
        user = User(email="test@example.com")
        db_session.add(user)
        db_session.commit()

        repr_str = repr(user)

        assert "User" in repr_str
        assert str(user.id) in repr_str

    def test_multiple_users(self, db_session):
        """Test creating multiple users with different emails."""
        users = [
            User(email="user1@example.com"),
            User(email="user2@example.com"),
            User(email="user3@example.com"),
        ]

        for user in users:
            db_session.add(user)
        db_session.commit()

        # Verify all users were created
        assert db_session.query(User).count() == 3

        # Verify each has unique ID
        ids = [user.id for user in users]
        assert len(ids) == len(set(ids))  # All IDs are unique

    def test_email_not_nullable(self, db_session):
        """Test that email field is required (not nullable)."""
        # This test verifies the model definition
        # In practice, this would fail at the database level
        from sqlalchemy.inspection import inspect

        mapper = inspect(User)
        email_column = mapper.columns["email"]

        assert email_column.nullable is False
