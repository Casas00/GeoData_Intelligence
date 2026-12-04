
import re

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.dataset_schema import DatasetSchema
from app.models.dataset_themes import DatasetTheme

from app.utils.schema_code_generator import (
    generate_theme_prefix,
    generate_unique_schema_prefix,
    generate_schema_code
)

from app.schemas.dataset_schema import (
    DatasetSchemaCreate,
    DatasetSchemaUpdate,
    DatasetSchemaVersionCreate
)


def get_available_schema_code(db:Session, theme:str, name:str, version:int) -> str:
    """
    Generate a compelte schema code using the registered 
    theme prefix and a unique entity prefix. 
    """    

    theme_record = get_or_create_theme(db, theme)

    used_prefixes = get_used_schema_prefixes(
        db,
        theme_record.theme,
        theme_record.theme_code
    )

    schema_prefix = generate_unique_schema_prefix(
        name, 
        used_prefixes
    )

    return generate_schema_code(
        theme_record.theme_code,
        schema_prefix,
        version
    )

def get_theme_by_name(db:Session, theme:str) -> DatasetTheme | None:
    """Retrieve a registered theme by its name"""

    normalized_theme = theme.strip().lower()

    return db.query(DatasetTheme).filter(
        DatasetTheme.theme == normalized_theme
    ).first()

def get_or_create_theme(db:Session, theme:str) -> DatasetTheme:
    """
    Retrieve an existing theme or registrer anew one 
    with a unqiue theme code
    """

    normalized_theme = theme.strip().lower()

    existing_theme = get_theme_by_name(db,normalized_theme)

    if existing_theme is not None:
        return existing_theme

    for _ in range(3):
        used_theme_codes = [
            result[0]
            for result in db.query(DatasetTheme.theme_code).all()
        ]

        theme_code = generate_theme_prefix(
            normalized_theme,
            used_theme_codes
        )

        new_theme = DatasetTheme(
            theme=normalized_theme,
            theme_code=theme_code
        )

        try:
            with db.begin_nested():
                db.add(new_theme)
                db.flush()

            return new_theme

        except IntegrityError:

            existing_theme = get_theme_by_name(
                db,
                normalized_theme
            )

            if existing_theme is not None:
                return existing_theme
                

    raise ValueError(
        f'Unable to register a unique prefix for theme "{normalized_theme}"'
    )

def get_used_schema_prefixes(db:Session, theme:str, theme_code:str) -> list[str]:
    """
    Retrieve entity prefiex alredy used within a theme.
    """

    existing_codes = (
        db.query(DatasetSchema.schema_code)
        .filter(DatasetSchema.theme == theme)
        .all()
    )

    used_prefiex = set()

    for (schema_code,) in existing_codes:
        if not schema_code.startswith(theme_code):
            continue

        if not re.fullmatch(r"\d{3}",schema_code[-3:]):
            continue

        schema_prefix = schema_code[len(theme_code):-3]

        if schema_prefix:
            used_prefiex.add(schema_prefix)

    return list(used_prefiex)

def extract_schema_prefix(schema_code:str, theme_code:str) -> str:
    """Extract the entity prefix from a complete schema code."""

    if not schema_code.startswith(theme_code):
        raise ValueError(
            f'Schema code "{schema_code}" does not match'
            f'theme code "{theme_code}".'
        )

    if not re.fullmatch(r"\d{3}", schema_code[-3:]):
        raise ValueError(
            f'Schema code "{schema_code}" does not have'
            'a valid three-digit version suffix.'
        )

    schema_prefix = schema_code[len(theme_code):-3]

    if not schema_prefix:
        raise ValueError(
            f'Schema code "{schema_code}" does not contain '
            'an entity prefix'
        )

    return schema_prefix

def get_schema_by_id(db:Session, schema_id: int) -> DatasetSchema | None:
    """Retrieve a logical schema by its database ID."""

    return db.query(DatasetSchema).filter(
        DatasetSchema.schema_id == schema_id
    ).first()

def get_schema_by_code(db:Session, schema_code: str) -> DatasetSchema | None:
    """Retrieves a logical shcema by its unique code."""

    return db.query(DatasetSchema).filter(
        DatasetSchema.schema_code == schema_code
    ).first()  

def get_schemas_by_name(db:Session, schema_name: str) -> list[DatasetSchema]:
    """Retrieve all logical schemas mathcing a name."""  

    return (
        db.query(DatasetSchema)
        .filter(DatasetSchema.name == schema_name)
        .order_by(
            DatasetSchema.theme,
            DatasetSchema.version
        )
        .all()
    )

def get_schemas(db:Session) -> list[DatasetSchema]:
    """Retrieves all logical schemas."""
    
    return db.query(DatasetSchema).order_by(
        DatasetSchema.name,
        DatasetSchema.version
    ).all()


def get_schema_versions(db:Session, schema_code:str) -> list[DatasetSchema]:
    """Retrive all versions of a logicla schema by code."""

    base_schema = get_schema_by_code(db, schema_code)

    if base_schema is None:
        return []

    return (
        db.query(DatasetSchema)
        .filter(
            DatasetSchema.theme == base_schema.theme,
            DatasetSchema.name == base_schema.name
        )
        .order_by(DatasetSchema.version.asc())
        .all()
    )

def get_schemas_by_theme(db:Session, theme:str) -> list[DatasetSchema]:

    normalized_theme = theme.strip().lower()

    return (
        db.query(DatasetSchema)
        .filter(DatasetSchema.theme == theme)
        .order_by(
            DatasetSchema.name,
            DatasetSchema.version
        )
        .all()
    )

def create_schema(db:Session, schema_data: DatasetSchemaCreate) -> DatasetSchema:
    """Create a new logical dataset schema."""

    theme = schema_data.theme.strip().lower()
    name = schema_data.name.strip()

    #1. Check whether a schema with the same name alredy exists within the same theme. 
    existing_schema = db.query(DatasetSchema).filter(
        DatasetSchema.name == name,
        DatasetSchema.theme == theme
    ).first()

    if existing_schema is not None:
        raise ValueError(
            f'A schema named "{name}" already exists '
            f'in theme "{theme}".'
        )

    #2. Determine the initial version
    version = 1

    try:
        #3. Generate the complet schema code. 
        schema_code = get_available_schema_code(
            db,
            theme,
            name,
            version
        )

        #4. Convert the Pydantic definition into a dictionary
        definition = schema_data.definition.model_dump(mode='json')

        #5. Build the SQLAlchemy object.
        new_schema = DatasetSchema(
            schema_code = schema_code,
            theme=theme,
            name=name,
            description=schema_data.description,
            version=version,
            definition=definition
        )

        #6. Persists the theme and logical schema together.
        db.add(new_schema)
        db.commit()

        db.refresh(new_schema)

        return new_schema

    except Exception:
        db.rollback()
        raise


def get_schema_for_update(db: Session,schema_id: int | None = None,schema_code: str | None = None) -> DatasetSchema | None:
    """Retrieve a schema using its ID, code, or both."""

    # 1. Check that at least one identifier was provided
    if schema_id is None and schema_code is None:
        raise ValueError(
            "At least one identifier (schema_id or schema_code) "
            "must be provided."
        )

    # 2. Build the query
    query = db.query(DatasetSchema)

    if schema_id is not None:
        query = query.filter(
            DatasetSchema.schema_id == schema_id
        )

    if schema_code is not None:
        query = query.filter(
            DatasetSchema.schema_code == schema_code
        )

    # 3. Retrieve the matching schema
    schema = query.first()

    if schema is not None:
        return schema

    # 4. Check whether both identifiers refer to different records
    if schema_id is not None and schema_code is not None:

        schema_by_id = get_schema_by_id(db, schema_id)
        schema_by_code = get_schema_by_code(db, schema_code)

        if (
            schema_by_id is not None
            and schema_by_code is not None
            and schema_by_id.schema_id != schema_by_code.schema_id
        ):
            raise ValueError(
                "The provided schema_id and schema_code "
                "refer to different schemas."
            )

    return None



def update_schema(db: Session,schema_data: DatasetSchemaUpdate,schema_id: int | None = None, schema_code: str | None = None) -> DatasetSchema | None:
    """Update the description of an existing logical schema."""

    # 1. Retrieve the schema
    schema = get_schema_for_update(
        db,
        schema_id,
        schema_code
    )

    if schema is None:
        return None

    # 2. Check whether the description was provided
    if "description" not in schema_data.model_fields_set:
        raise ValueError(
            "No fields were provided for updating the schema."
        )

    # 3. Update the description
    schema.description = schema_data.description

    try:
        db.commit()
        db.refresh(schema)

        return schema

    except Exception:
        db.rollback()
        raise

def get_latest_schema_version(db:Session, schema_code:str) -> DatasetSchema | None:
    """Retrieve the latest version of a logical schema by code."""

    base_schema = get_schema_by_code(db, schema_code)

    if base_schema is None:
        return None

    return (
        db.query(DatasetSchema)
        .filter(
            DatasetSchema.theme == base_schema.theme,
            DatasetSchema.name == base_schema.name
        )
        .order_by(DatasetSchema.version.desc())
        .first()
    )

def create_schema_version(db:Session, schema_code:str,schema_data: DatasetSchemaVersionCreate) -> DatasetSchema | None:
    """Create a new version of an existing logical schema."""

    #1. Retrieve the latest version.
    latest_schema = get_latest_schema_version(
        db,
        schema_code
    )

    if latest_schema is None:
        return None

    theme= latest_schema.theme
    name= latest_schema.name
    version= latest_schema.version + 1 

    try:
        #2. Retrieve the registered theme.
        theme_record = get_theme_by_name(db, theme)

        if theme_record is None:
            raise ValueError(
                f"Theme '{theme}' is not registered"
            )

        #3. Recover the original entity prefix.
        schema_prefix = extract_schema_prefix(
            latest_schema.schema_code,
            theme_record.theme_code
        )

        #4. Generate the new version code.
        new_schema_code = generate_schema_code(
            theme_record.theme_code,
            schema_prefix,
            version
        )

        #5. Convert the Pydantic definition.
        definition = schema_data.definition.model_dump(
            mode='json'
        )

        #6. Build the new SQLAlchemy object
        new_schema = DatasetSchema(
            schema_code = new_schema_code,
            name=name,
            theme=theme,
            description = schema_data.description,
            version=version,
            definition=definition
        )

        #7. Persists the new version.
        db.add(new_schema)
        db.commit()

        db.refresh(new_schema)

        return new_schema

    except Exception:
        db.rollback()
        raise