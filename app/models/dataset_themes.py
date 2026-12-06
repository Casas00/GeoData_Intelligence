
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    UniqueConstraint
)

from sqlalchemy.sql import func
from app.database.base import Base


class DatasetTheme(Base):
    __tablename__ = 'dataset_themes'

    __table_args__ = (
        UniqueConstraint(
            'theme',
            name='uq_dataset_themes_theme'
        ),
        UniqueConstraint(
            'theme_code',
            name='uq_dataset_themes_theme_code'
        ),
        {'schema': 'metadata'}
    )

    theme_id = Column(
        Integer,
        primary_key=True
    )

    theme = Column(
        String(100),
        nullable=False
    )

    theme_code = Column(
        String(10),
        nullable=False
    )

    description = Column(
        Text,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )
