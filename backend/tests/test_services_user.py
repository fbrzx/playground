"""Tests for UserService."""
import pytest
import uuid

from app.models.user import User
from app.services.user_service import UserService


class TestUserService:
    """Test suite for UserService."""

    def test_create_user_success(self, db_session):
        """Test successfully creating a new user."""
        email = "test@example.com"
        user = UserService.create_user(db_session, email)

        assert user is not None
        assert user.email == email
        assert isinstance(user.id, uuid.UUID)

    def test_create_user_normalizes_email(self, db_session):
        """Test that create_user normalizes email."""
        email = "Test@Example.COM"
        user = UserService.create_user(db_session, email)

        assert user is not None
        assert user.email == "test@example.com"

    def test_create_user_duplicate_returns_none(self, db_session):
        """Test that creating duplicate user returns None."""
        email = "test@example.com"

        # Create first user
        user1 = UserService.create_user(db_session, email)
        assert user1 is not None

        # Attempt to create duplicate
        user2 = UserService.create_user(db_session, email)
        assert user2 is None

    def test_get_user_by_email_exists(self, db_session):
        """Test retrieving an existing user by email."""
        email = "test@example.com"
        created_user = UserService.create_user(db_session, email)

        # Retrieve user
        retrieved_user = UserService.get_user_by_email(db_session, email)

        assert retrieved_user is not None
        assert retrieved_user.id == created_user.id
        assert retrieved_user.email == email

    def test_get_user_by_email_not_exists(self, db_session):
        """Test retrieving a non-existent user returns None."""
        user = UserService.get_user_by_email(db_session, "nonexistent@example.com")
        assert user is None

    def test_get_user_by_email_case_insensitive(self, db_session):
        """Test that email lookup is case-insensitive."""
        # Create user with lowercase email
        UserService.create_user(db_session, "test@example.com")

        # Try to retrieve with different cases
        user1 = UserService.get_user_by_email(db_session, "TEST@EXAMPLE.COM")
        user2 = UserService.get_user_by_email(db_session, "Test@Example.Com")
        user3 = UserService.get_user_by_email(db_session, "test@example.com")

        assert user1 is not None
        assert user2 is not None
        assert user3 is not None
        assert user1.id == user2.id == user3.id

    def test_get_user_by_id_exists(self, db_session):
        """Test retrieving a user by ID."""
        created_user = UserService.create_user(db_session, "test@example.com")

        # Retrieve by ID
        retrieved_user = UserService.get_user_by_id(db_session, created_user.id)

        assert retrieved_user is not None
        assert retrieved_user.id == created_user.id
        assert retrieved_user.email == created_user.email

    def test_get_user_by_id_not_exists(self, db_session):
        """Test retrieving a non-existent user by ID returns None."""
        random_uuid = uuid.uuid4()
        user = UserService.get_user_by_id(db_session, random_uuid)
        assert user is None

    def test_get_or_create_user_creates_new(self, db_session):
        """Test get_or_create_user creates a new user if not exists."""
        email = "test@example.com"
        user, created = UserService.get_or_create_user(db_session, email)

        assert user is not None
        assert created is True
        assert user.email == email

    def test_get_or_create_user_gets_existing(self, db_session):
        """Test get_or_create_user returns existing user (US 2.2 AC 2)."""
        email = "test@example.com"

        # Create user first
        first_user = UserService.create_user(db_session, email)

        # Get or create should return existing user
        user, created = UserService.get_or_create_user(db_session, email)

        assert user is not None
        assert created is False
        assert user.id == first_user.id
        assert user.email == email

    def test_get_or_create_user_normalizes_email(self, db_session):
        """Test get_or_create_user normalizes email."""
        # Create with lowercase
        UserService.create_user(db_session, "test@example.com")

        # Get or create with uppercase
        user, created = UserService.get_or_create_user(db_session, "TEST@EXAMPLE.COM")

        assert user is not None
        assert created is False  # Should find existing user
        assert user.email == "test@example.com"

    def test_user_exists_true(self, db_session):
        """Test user_exists returns True for existing user."""
        email = "test@example.com"
        UserService.create_user(db_session, email)

        assert UserService.user_exists(db_session, email) is True

    def test_user_exists_false(self, db_session):
        """Test user_exists returns False for non-existent user."""
        assert UserService.user_exists(db_session, "nonexistent@example.com") is False

    def test_user_exists_case_insensitive(self, db_session):
        """Test user_exists is case-insensitive."""
        UserService.create_user(db_session, "test@example.com")

        assert UserService.user_exists(db_session, "TEST@EXAMPLE.COM") is True
        assert UserService.user_exists(db_session, "Test@Example.Com") is True

    def test_count_users_zero(self, db_session):
        """Test count_users returns 0 when no users exist."""
        count = UserService.count_users(db_session)
        assert count == 0

    def test_count_users_multiple(self, db_session):
        """Test count_users returns correct count."""
        emails = ["user1@example.com", "user2@example.com", "user3@example.com"]

        for email in emails:
            UserService.create_user(db_session, email)

        count = UserService.count_users(db_session)
        assert count == 3

    def test_count_users_increments(self, db_session):
        """Test count_users increments correctly."""
        assert UserService.count_users(db_session) == 0

        UserService.create_user(db_session, "user1@example.com")
        assert UserService.count_users(db_session) == 1

        UserService.create_user(db_session, "user2@example.com")
        assert UserService.count_users(db_session) == 2

    def test_create_multiple_users(self, db_session):
        """Test creating multiple users with different emails."""
        emails = [
            "user1@example.com",
            "user2@example.com",
            "user3@example.com",
        ]

        for email in emails:
            user = UserService.create_user(db_session, email)
            assert user is not None

        # Verify all users exist
        for email in emails:
            user = UserService.get_user_by_email(db_session, email)
            assert user is not None
            assert user.email == email

    def test_session_rollback_on_error(self, db_session):
        """Test that session is rolled back on error."""
        email = "test@example.com"

        # Create first user
        UserService.create_user(db_session, email)

        # Attempt to create duplicate (should return None, not raise)
        result = UserService.create_user(db_session, email)
        assert result is None

        # Session should still be usable
        new_user = UserService.create_user(db_session, "new@example.com")
        assert new_user is not None
