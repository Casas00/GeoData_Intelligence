from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.dataset_themes import (
    DatasetThemeCreate,
    DatasetThemeUpdate,
    DatasetThemeResponse
)

from app.services.dataset_theme_services import (
    get_theme_by_id,
    get_theme_by_name,
    get_theme_by_code,
    get_themes,
    create_theme,
    update_theme
)

router = APIRouter(
    prefix='/dataset-themes',
    tags=["Admin - Dataset Themes"],
    include_in_schema=True
)

@router.get("/", response_model=list[DatasetThemeResponse], status_code=status.HTTP_201_CREATED)
def read_themes(db:Session = Depends(get_db)):
    """Retrieve all registered dataset themes."""

    return get_themes(db)

@router.get("/{theme_id}",response_model=DatasetThemeResponse)
def read_theme_by_id(
    theme_id: int,
    db: Session = Depends(get_db)):

    """Retrieve a dataset theme by its ID."""

    theme = get_theme_by_id(db, theme_id)

    if not theme:
        raise HTTPException(
            status_code=404,
            detail=f"Theme with ID {theme_id} not found."
        )

    return theme

@router.get("/name/{theme}",response_model=DatasetThemeResponse)
def read_theme_by_name(
    theme: str,
    db: Session = Depends(get_db)
):
    """Retrieve a dataset theme by its name."""

    result = get_theme_by_name(db, theme)

    if not result:
        raise HTTPException(
            status_code=404,
            detail=f"Theme with name '{theme}' not found."
        )

    return result

@router.get("/code/{theme_code}",response_model=DatasetThemeResponse)
def read_theme_by_code(
    theme_code:str, 
    db:Session = Depends(get_db)
):
    """Retrieve a dataset theme by its code."""

    result = get_theme_by_code(db,theme_code)

    if not result:
        raise HTTPException(
            status_code=404,
            detail=f"Theme with code '{theme_code}' not found."
        )

    return result

@router.post("/",response_model=DatasetThemeResponse)
def create_new_theme(
    theme_data: DatasetThemeCreate,
    db: Session = Depends(get_db)
):
    """Create a new dataset theme."""

    try:
        return create_theme(db, theme_data)

    except ValueError as error:
        message = str(error)

        if 'already exists' in message.lower():
            raise HTTPException(
                status_code = 409,
                detail = message
            )

        raise HTTPException(
            status_code = 400,
            detail = message
        )

@router.patch("/name/{theme}", response_model=DatasetThemeResponse)
def update_theme_by_name(
    theme: str,
    theme_data: DatasetThemeUpdate,
    db: Session = Depends(get_db)
):
    """Update a dataset theme description using its name"""

    try:
        return update_theme(db, theme, theme_data)

    except ValueError as error:
        message = str(error)

        if "was not found" in message.lower():
            code = 404

        elif "no update data" in message.lower():
            code = 422

        else:
            code = 400

        raise HTTPException(
            status_code=code,
            detail = message
        )

@router.patch("/code/{theme_code}",response_model=DatasetThemeResponse)
def update_theme_by_code(
    theme_code: str,
    theme_data: DatasetThemeUpdate,
    db: Session = Depends(get_db)
):
    """Update a daatset theme description using its code."""

    try:
        return update_theme(db, theme_code, theme_data)

    except ValueError as error:
        message = str(error)

        if "was not found" in message.lower():
            code = 404

        elif "no update data" in message.lower():
            code = 422

        else:
            code = 400

        raise HTTPException(
            status_code=code,
            detail=message
        )

    
    