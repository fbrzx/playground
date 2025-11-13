"""Base model with common fields and utilities."""
from datetime import datetime
from sqlalchemy import Column, DateTime
from sqlalchemy.ext.declarative import declared_attr


class TimestampMixin:
    """Mixin that adds created_at and updated_at timestamp fields."""

    @declared_attr
    def created_at(cls):
        """Timestamp when the record was created."""
        return Column(
            DateTime,
            default=datetime.utcnow,
            nullable=False,
            index=True
        )

    @declared_attr
    def updated_at(cls):
        """Timestamp when the record was last updated."""
        return Column(
            DateTime,
            default=datetime.utcnow,
            onupdate=datetime.utcnow,
            nullable=False
        )


class ModelUtilsMixin:
    """Mixin with utility methods for models."""

    def to_dict(self) -> dict:
        """
        Convert model instance to dictionary.

        Returns:
            dict: Dictionary representation of the model
        """
        return {
            column.name: getattr(self, column.name)
            for column in self.__table__.columns
        }

    def __repr__(self) -> str:
        """
        String representation of the model.

        Returns:
            str: String representation showing class name and primary key
        """
        primary_keys = [
            f"{key.name}={getattr(self, key.name)}"
            for key in self.__table__.primary_key
        ]
        return f"<{self.__class__.__name__}({', '.join(primary_keys)})>"
