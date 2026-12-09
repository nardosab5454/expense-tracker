
import sqlite3
import tempfile
import unittest

from pathlib import Path

from database.db import (
    initialize_database,
    get_connection,
    get_categories,
    get_expenses
)


class TestDatabase(unittest.TestCase):

    def setUp(self):
        """
        Create a temporary database for each test.
        """

        self.temp_directory = tempfile.TemporaryDirectory()

        self.test_db_path = (
            Path(self.temp_directory.name) / "test_expenses.db"
        )

        initialize_database(self.test_db_path)

    def tearDown(self):
        """
        Remove the temporary database after testing.
        """

        self.temp_directory.cleanup()

    def test_database_initialization(self):
        """
        Check that database initialization works.
        """

        categories = get_categories(self.test_db_path)

        self.assertEqual(len(categories), 8)

    def test_default_categories(self):
        """
        Check that default categories exist.
        """

        categories = get_categories(self.test_db_path)

        category_names = [
            category["name"] for category in categories
        ]

        self.assertIn("Food", category_names)
        self.assertIn("Transportation", category_names)
        self.assertIn("Education", category_names)

    def test_insert_and_retrieve_expense(self):
        """
        Insert a test expense and retrieve it.
        """

        connection = get_connection(self.test_db_path)

        try:
            category = connection.execute(
                """
                SELECT id
                FROM categories
                WHERE name = ?
                """,
                ("Food",)
            ).fetchone()

            connection.execute(
                """
                INSERT INTO expenses (
                    title,
                    amount,
                    category_id,
                    expense_date,
                    description
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    "Test Lunch",
                    150.00,
                    category["id"],
                    "2026-12-10",
                    "Test transaction only"
                )
            )

            connection.commit()

        finally:
            connection.close()

        expenses = get_expenses(self.test_db_path)

        self.assertEqual(len(expenses), 1)
        self.assertEqual(expenses[0]["title"], "Test Lunch")
        self.assertEqual(expenses[0]["amount"], 150.00)
        self.assertEqual(expenses[0]["category"], "Food")

    def test_reject_negative_amount(self):
        """
        Check that negative expenses are rejected.
        """

        connection = get_connection(self.test_db_path)

        try:
            category = connection.execute(
                """
                SELECT id
                FROM categories
                WHERE name = ?
                """,
                ("Food",)
            ).fetchone()

            with self.assertRaises(sqlite3.IntegrityError):

                connection.execute(
                    """
                    INSERT INTO expenses (
                        title,
                        amount,
                        category_id,
                        expense_date
                    )
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        "Invalid Expense",
                        -100,
                        category["id"],
                        "2026-12-10"
                    )
                )

        finally:
            connection.close()

    def test_reject_invalid_category(self):
        """
        Check that invalid category references are rejected.
        """

        connection = get_connection(self.test_db_path)

        try:
            with self.assertRaises(sqlite3.IntegrityError):

                connection.execute(
                    """
                    INSERT INTO expenses (
                        title,
                        amount,
                        category_id,
                        expense_date
                    )
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        "Invalid Category Expense",
                        100,
                        9999,
                        "2026-12-10"
                    )
                )

        finally:
            connection.close()


if __name__ == "__main__":
    unittest.main()
