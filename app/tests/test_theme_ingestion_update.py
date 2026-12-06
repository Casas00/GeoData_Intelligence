
"""
Integration tests for dataset theme creation and update.

Run from the project root:
    python -m app.tests.test_theme_ingestion_update
"""

from uuid import uuid4

from app.database.connection import SessionLocal

from app.models.dataset_themes import DatasetTheme

from app.schemas.dataset_themes import (
    DatasetThemeCreate,
    DatasetThemeUpdate
)

from app.services.dataset_theme_services import (
    get_theme_by_id,
    get_theme_by_name,
    get_theme_by_code,
    get_themes,
    create_theme,
    update_theme
)


def run_theme_tests():

    db = SessionLocal()

    created_theme_ids = []

    try:
        print("\n========== DATASET THEME TESTS ==========\n")

        # --------------------------------------------------
        # 1. Retrieve all themes
        # --------------------------------------------------

        print("TEST 1: Retrieve all themes")

        themes = get_themes(db)

        for theme in themes:
            print(
                theme.theme_id,
                theme.theme,
                theme.theme_code
            )

        print(f"Existing themes: {len(themes)}")
        print("TEST 1 PASSED\n")

        # --------------------------------------------------
        # 2. Create a new theme
        # --------------------------------------------------

        print("TEST 2: Create theme")

        unique_suffix = uuid4().hex[:8]

        theme_name = f"test_hydrology_{unique_suffix}"

        theme_data = DatasetThemeCreate(
            theme=theme_name,
            description="Theme created for integration testing."
        )

        new_theme = create_theme(db, theme_data)

        created_theme_ids.append(new_theme.theme_id)

        print("Theme ID:", new_theme.theme_id)
        print("Theme:", new_theme.theme)
        print("Theme code:", new_theme.theme_code)
        print("Description:", new_theme.description)

        assert new_theme.theme == theme_name
        assert new_theme.theme_code
        assert new_theme.description

        print("TEST 2 PASSED\n")

        # --------------------------------------------------
        # 3. Retrieve theme by ID
        # --------------------------------------------------

        print("TEST 3: Retrieve theme by ID")

        theme_by_id = get_theme_by_id(
            db,
            new_theme.theme_id
        )

        assert theme_by_id is not None
        assert theme_by_id.theme_id == new_theme.theme_id

        print("TEST 3 PASSED\n")

        # --------------------------------------------------
        # 4. Retrieve theme by name
        # --------------------------------------------------

        print("TEST 4: Retrieve theme by name")

        theme_by_name = get_theme_by_name(
            db,
            theme_name.upper()
        )

        assert theme_by_name is not None
        assert theme_by_name.theme_id == new_theme.theme_id

        print("TEST 4 PASSED\n")

        # --------------------------------------------------
        # 5. Retrieve theme by code
        # --------------------------------------------------

        print("TEST 5: Retrieve theme by code")

        theme_by_code = get_theme_by_code(
            db,
            new_theme.theme_code.lower()
        )

        assert theme_by_code is not None
        assert theme_by_code.theme_id == new_theme.theme_id

        print("TEST 5 PASSED\n")

        # --------------------------------------------------
        # 6. Prevent duplicate theme creation
        # --------------------------------------------------

        print("TEST 6: Prevent duplicate theme")

        duplicate_data = DatasetThemeCreate(
            theme=theme_name.upper(),
            description="Duplicate theme test."
        )

        try:
            create_theme(db, duplicate_data)
            raise AssertionError(
                "Duplicate theme was unexpectedly created."
            )

        except ValueError as error:
            print("Expected error:", error)

        print("TEST 6 PASSED\n")

        # --------------------------------------------------
        # 7. Update theme by name
        # --------------------------------------------------

        print("TEST 7: Update theme by name")

        new_description = "Updated description using theme name."

        update_data = DatasetThemeUpdate(
            description=new_description
        )

        updated_theme = update_theme(
            db,
            theme_name,
            update_data
        )

        assert updated_theme.description == new_description

        print("Updated description:", updated_theme.description)
        print("TEST 7 PASSED\n")

        # --------------------------------------------------
        # 8. Update theme by code
        # --------------------------------------------------

        print("TEST 8: Update theme by code")

        new_description = "Updated description using theme code."

        update_data = DatasetThemeUpdate(
            description=new_description
        )

        updated_theme = update_theme(
            db,
            new_theme.theme_code,
            update_data
        )

        assert updated_theme.description == new_description

        print("Updated description:", updated_theme.description)
        print("TEST 8 PASSED\n")

        # --------------------------------------------------
        # 9. Clear theme description
        # --------------------------------------------------

        print("TEST 9: Clear theme description")

        update_data = DatasetThemeUpdate(
            description=""
        )

        updated_theme = update_theme(
            db,
            new_theme.theme_code,
            update_data
        )

        assert updated_theme.description == ""

        print("Description:", repr(updated_theme.description))
        print("TEST 9 PASSED\n")

        # --------------------------------------------------
        # 10. Prevent update with unknown identifier
        # --------------------------------------------------

        print("TEST 10: Unknown theme identifier")

        try:
            update_theme(
                db,
                "non_existing_theme",
                DatasetThemeUpdate(
                    description="This should not be saved."
                )
            )

            raise AssertionError(
                "Unknown theme was unexpectedly updated."
            )

        except ValueError as error:
            print("Expected error:", error)

        print("TEST 10 PASSED\n")

        # --------------------------------------------------
        # 11. Prevent update without data
        # --------------------------------------------------

        print("TEST 11: Empty update")

        try:
            update_theme(
                db,
                new_theme.theme_code,
                DatasetThemeUpdate()
            )

            raise AssertionError(
                "Empty update was unexpectedly accepted."
            )

        except ValueError as error:
            print("Expected error:", error)

        print("TEST 11 PASSED\n")

        print("\n========== ALL TESTS PASSED ==========\n")

    finally:

        # --------------------------------------------------
        # Cleanup test records
        # --------------------------------------------------

        print("Cleaning up test records...")

        try:
            for theme_id in created_theme_ids:

                test_theme = get_theme_by_id(
                    db,
                    theme_id
                )

                if test_theme:
                    db.delete(test_theme)

            db.commit()

            print("Test records successfully removed.")

        except Exception:
            db.rollback()
            print("WARNING: Test cleanup failed.")
            raise

        finally:
            db.close()


if __name__ == "__main__":
    run_theme_tests()
