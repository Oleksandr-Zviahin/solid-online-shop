from datetime import datetime

from sqlalchemy import DateTime, Text
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all ORM models."""

    # The schema uses TEXT for strings and TIMESTAMPTZ for timestamps.
    type_annotation_map = {
        str: Text,
        datetime: DateTime(timezone=True),
    }
