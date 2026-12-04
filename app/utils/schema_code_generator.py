
import unicodedata


def normalize_name(value: str) -> str:
    """
    Normalize a theme or schema name by removing diacritics,
    spaces and non-alphabetic characters.
    """

    if not isinstance(value, str) or not value.strip():
        raise ValueError("The value must be a non-empty string.")

    normalized = unicodedata.normalize("NFKD", value)

    letters = "".join(
        character
        for character in normalized
        if character.isalpha()
        and not unicodedata.combining(character)
    )

    normalized = letters.upper()

    if not normalized:
        raise ValueError("The value must contain alphabetic characters.")

    return normalized


# ---------------------------------------------------------
# THEME PREFIX GENERATION
# ---------------------------------------------------------

def generate_theme_prefix(
    theme: str,
    used_theme_codes: list[str] | set[str] | tuple[str, ...] = ()
) -> str:
    """
    Generate a unique prefix for a theme.

    Strategy:
    1. Try the first three letters.
    2. If occupied, progressively increase the prefix length.
    3. If all candidates are occupied, append a numeric suffix.
    """

    normalized_theme = normalize_name(theme)

    used_codes = {
        code.upper()
        for code in used_theme_codes
    }

    max_length = min(len(normalized_theme), 10)

    # Try progressively longer prefixes.
    for length in range(3, max_length + 1):
        candidate = normalized_theme[:length]

        if candidate not in used_codes:
            return candidate

    # Numeric fallback: preserve a maximum length of 10.
    base = normalized_theme[:8]

    for suffix in range(1, 100):
        candidate = f"{base}{suffix:02d}"

        if candidate not in used_codes:
            return candidate

    raise ValueError(
        f"Unable to generate a unique theme prefix for '{theme}'."
    )


# ---------------------------------------------------------
# SCHEMA NAME PREFIX GENERATION
# ---------------------------------------------------------

def generate_schema_prefix(name: str) -> str:
    """Generate a five-letter prefix from a schema name."""

    normalized_name = normalize_name(name)

    return normalized_name[:5]


def generate_alternative_prefix(name: str) -> str:
    """
    Generate an alternative prefix using the first three
    and last two letters.
    """

    normalized_name = normalize_name(name)

    if len(normalized_name) <= 5:
        return normalized_name

    return normalized_name[:3] + normalized_name[-2:]


def generate_numeric_prefix(name: str, suffix: int) -> str:
    """
    Generate a prefix using the first three letters
    and a two-digit numeric suffix.
    """

    normalized_name = normalize_name(name)
    base = normalized_name[:3]

    if suffix < 1 or suffix > 99:
        raise ValueError("The suffix must be between 1 and 99.")

    return f"{base}{suffix:02d}"


def generate_unique_schema_prefix(
    name: str,
    used_schema_prefixes: list[str] | set[str] | tuple[str, ...] = ()
) -> str:
    """
    Generate a unique schema-name prefix.

    Strategy:
    1. First five letters.
    2. First three + last two letters.
    3. First three letters + numeric suffix.
    """

    used_prefixes = {
        prefix.upper()
        for prefix in used_schema_prefixes
    }

    candidates = [
        generate_schema_prefix(name),
        generate_alternative_prefix(name)
    ]

    for candidate in candidates:
        if candidate not in used_prefixes:
            return candidate

    for suffix in range(1, 100):
        candidate = generate_numeric_prefix(name, suffix)

        if candidate not in used_prefixes:
            return candidate

    raise ValueError(
        f"Unable to generate a unique schema prefix for '{name}'."
    )


# ---------------------------------------------------------
# VERSION GENERATION
# ---------------------------------------------------------

def generate_version_code(version: int) -> str:
    """Generate a three-digit version code."""

    if not isinstance(version, int) or isinstance(version, bool):
        raise ValueError("Version must be an integer.")

    if version < 1:
        raise ValueError("Version must be greater than zero.")

    return f"{version:03d}"


# ---------------------------------------------------------
# COMPLETE SCHEMA CODE
# ---------------------------------------------------------

def generate_schema_code(
    theme_code: str,
    schema_prefix: str,
    version: int
) -> str:
    """
    Compose the complete schema code.

    Format:
        THEME_CODE + SCHEMA_PREFIX + VERSION
    """

    if not theme_code or not theme_code.strip():
        raise ValueError("Theme code cannot be empty.")

    if not schema_prefix or not schema_prefix.strip():
        raise ValueError("Schema prefix cannot be empty.")

    normalized_theme_code = theme_code.strip().upper()
    normalized_schema_prefix = schema_prefix.strip().upper()

    version_code = generate_version_code(version)

    return (
        f"{normalized_theme_code}"
        f"{normalized_schema_prefix}"
        f"{version_code}"
    )
