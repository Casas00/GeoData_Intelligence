
from app.utils.schema_code_generator import (
    normalize_name,
    generate_theme_prefix,
    generate_schema_prefix,
    generate_alternative_prefix,
    generate_unique_schema_prefix,
    generate_version_code,
    generate_schema_code
)


def test_normalization():
    print("\n--- NORMALIZATION ---")

    result = normalize_name("Hidrología")
    print(f"Hidrología -> {result}")

    assert result == "HIDROLOGIA"


def test_theme_prefixes():
    print("\n--- THEME PREFIX GENERATION ---")

    themes = [
        ("hydrology", []),
        ("hydraulics", ["HYD"]),
        ("hydrography", ["HYD", "HYDR"]),
        ("urbanism", ["HYD", "HYDR", "HYDRO"])
    ]

    expected = ["HYD", "HYDR", "HYDRO", "URB"]

    for (theme, used_codes), expected_code in zip(themes, expected):
        result = generate_theme_prefix(theme, used_codes)

        print(
            f"Theme: {theme:<15} "
            f"Used: {used_codes!s:<25} "
            f"Result: {result}"
        )

        assert result == expected_code


def test_schema_prefixes():
    print("\n--- SCHEMA PREFIX GENERATION ---")

    name = "Water Bodies"

    first = generate_schema_prefix(name)
    alternative = generate_alternative_prefix(name)

    print(f"Schema name: {name}")
    print(f"First prefix: {first}")
    print(f"Alternative prefix: {alternative}")

    assert first == "WATER"
    assert alternative == "WATES"


def test_unique_schema_prefixes():
    print("\n--- UNIQUE SCHEMA PREFIX GENERATION ---")

    name = "Water Resources"

    scenarios = [
        [],
        ["WATER"],
        ["WATER", "WATES"]
    ]

    expected = ["WATER", "WATES", "WAT01"]

    for used, expected_prefix in zip(scenarios, expected):
        result = generate_unique_schema_prefix(name, used)

        print(f"Used prefixes: {used!s:<25} Result: {result}")

        assert result == expected_prefix


def test_version_generation():
    print("\n--- VERSION GENERATION ---")

    for version in [1, 2, 3, 10, 25]:
        result = generate_version_code(version)

        print(f"Version {version:<3} -> {result}")

        assert result == f"{version:03d}"


def test_complete_schema_codes():
    print("\n--- COMPLETE SCHEMA CODES ---")

    scenarios = [
        ("HYD", "WATER", 1, "HYDWATER001"),
        ("HYD", "WATER", 2, "HYDWATER002"),
        ("URB", "WATER", 1, "URBWATER001"),
        ("HID", "AREAS", 1, "HIDAREAS001")
    ]

    for theme_code, schema_prefix, version, expected in scenarios:
        result = generate_schema_code(
            theme_code,
            schema_prefix,
            version
        )

        print(f"{theme_code} + {schema_prefix} + {version} -> {result}")

        assert result == expected


def test_complete_generation_workflow():
    print("\n--- COMPLETE GENERATION WORKFLOW ---")

    # 1. Generate theme prefix
    theme = "urbanism"
    theme_code = generate_theme_prefix(theme, [])

    # 2. Generate entity prefix
    entity = "Water Bodies"
    schema_prefix = generate_unique_schema_prefix(entity, [])

    # 3. Generate complete schema code
    schema_code = generate_schema_code(
        theme_code,
        schema_prefix,
        1
    )

    print(f"Theme: {theme}")
    print(f"Theme prefix: {theme_code}")
    print(f"Entity: {entity}")
    print(f"Entity prefix: {schema_prefix}")
    print(f"Complete code: {schema_code}")

    assert theme_code == "URB"
    assert schema_prefix == "WATER"
    assert schema_code == "URBWATER001"


def run_tests():
    test_normalization()
    test_theme_prefixes()
    test_schema_prefixes()
    test_unique_schema_prefixes()
    test_version_generation()
    test_complete_schema_codes()
    test_complete_generation_workflow()

    print("\n===================================")
    print("ALL TESTS COMPLETED SUCCESSFULLY")
    print("===================================")


if __name__ == "__main__":
    run_tests()
