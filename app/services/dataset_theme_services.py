from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.dataset_themes import DatasetTheme

from app.utils.schema_code_generator import generate_theme_prefix

from app.schemas.dataset_themes import (
    DatasetThemeCreate,
    DatasetThemeUpdate
)

def get_theme_by_id(
        db: Session,
        theme_id: int
) -> DatasetTheme | None:
    """Retrieve a theme by its database ID."""

    return db.query(DatasetTheme).filter(
        DatasetTheme.theme_id == theme_id
    ).first()

def get_theme_by_name(
        db:Session,
        theme: str
) -> DatasetTheme | None:
    """Retrieve a theme by its name"""

    normalized_theme = theme.strip().lower()

    return db.query(DatasetTheme).filter(
        DatasetTheme.theme == normalized_theme
    ).first()

def get_theme_by_code(
        db: Session,
        theme_code: str
) -> DatasetTheme | None:
    """Retrieve a theme by its code"""

    normalized_code = theme_code.strip().upper()

    return db.query(DatasetTheme).filter(
        DatasetTheme.theme_code == normalized_code
    ).first()

def get_themes(
    db:Session,
) -> list[DatasetTheme]:
    """Retrieve all registered themes."""

    return db.query(DatasetTheme).order_by(
        DatasetTheme.theme
    ).all()

def create_theme(
        db:Session,
        theme_data: DatasetThemeCreate
) -> DatasetTheme:
    """Create and persist a new dataset theme."""

    normalized_theme = theme_data.theme.strip().lower()

    existing_theme = get_theme_by_name(
        db,
        normalized_theme
    )

    if existing_theme:
        raise ValueError(
            f"Theme '{normalized_theme}' already exists."
        ) 

    used_theme_codes = [
        code[0]
        for code in db.query(DatasetTheme.theme_code).all()
    ]

    theme_code = generate_theme_prefix(
        normalized_theme,
        used_theme_codes
    )

    new_theme = DatasetTheme(
        theme=normalized_theme,
        theme_code=theme_code,
        description=theme_data.description.strip()
    )

    try:
        db.add(new_theme)
        db.commit()
        db.refresh(new_theme)

    except IntegrityError:
        db.rollback()
        raise ValueError(
            "The theme could not be created because a duplicate theme name or theme code was detected"
        )

    return new_theme


def update_theme(
        db: Session,
        theme_identifier: str,
        theme_data: DatasetThemeUpdate
) -> DatasetTheme:
    """Update an existing dataset theme description."""

    identifier = theme_identifier.strip()

    if not identifier:
        raise ValueError("Theme identifier cannot be empty.")

    if identifier.isupper():
        theme = get_theme_by_code(db, identifier)
    else:
        theme = get_theme_by_name(db, identifier)

    if not theme:
        raise ValueError(
            f"Theme '{identifier}' was not found."
        )

    update_data = theme_data.model_dump(
        exclude_unset=True
    )

    if not update_data:
        raise ValueError(
            "No update data was provided."
        )

    if "description" in update_data:
        description = update_data["description"]

        if description is not None:
            theme.description = description.strip()

    try:
        db.commit()
        db.refresh(theme)

    except IntegrityError:
        db.rollback()
        raise ValueError(
            "The theme could not be updated."
        )

    return theme
