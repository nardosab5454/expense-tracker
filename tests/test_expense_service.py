
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from database import db

from services.expense_service import (
    add_expense,
    update_expense,
    delete_expense,
    get_expense_by_id,
)


class TestExpenseService(unittest.TestCase):

    def setUp(self):

        self.temp_directory = tempfile.TemporaryDirectory()

        self.test_db_path = (
            Path(self.temp_directory.name) / "test_expenses.db"
        )

        db.initialize_database(self.test_db_path)

        # Make service functions use the temporary test database.
        self.connection_patcher = patch(
            "services.expense_service.get_connection",
            side_effect=lambda: db.get_connection(self.test_db_path)
        )

        self.connection_patcher.start()

        categories = db.get_categories(self.test_db_path)

        self.food_category_id = next(
            category["id"]
            for category in categories
            if category["name"] == "Food"
        )

    def tearDown(self):

        self.connection_patcher.stop()

        self.temp_directory.cleanup()

    def test_add_expense(self):

        add_expense(
            title="Test Lunch",
            amount=150,
            category_id=self.food_category_id,
            expense_date="2026-12-10",
            description="Test transaction"
        )

        expense = get_expense_by_id(1)

        self.assertIsNotNone(expense)
        self.assertEqual(expense["title"], "Test Lunch")
        self.assertEqual(expense["amount"], 150)
        self.assertEqual(expense["category"], "Food")

    def test_update_expense(self):

        add_expense(
            "Test Lunch",
            150,
            self.food_category_id,
            "2026-12-10"
        )

        update_expense(
            expense_id=1,
            title="Updated Lunch",
            amount=200,
            category_id=self.food_category_id,
            expense_date="2026-12-10",
            description="Updated description"
        )

        expense = get_expense_by_id(1)

        self.assertEqual(expense["title"], "Updated Lunch")
        self.assertEqual(expense["amount"], 200)
        self.assertEqual(
            expense["description"],
            "Updated description"
        )

    def test_delete_expense(self):

        add_expense(
            "Test Lunch",
            150,
            self.food_category_id,
            "2026-12-10"
        )

        delete_expense(1)

        expense = get_expense_by_id(1)

        self.assertIsNone(expense)

    def test_reject_negative_amount(self):

        with self.assertRaises(ValueError):

            add_expense(
                "Invalid Expense",
                -100,
                self.food_category_id,
                "2026-12-10"
            )

    def test_reject_empty_title(self):

        with self.assertRaises(ValueError):

            add_expense(
                "",
                100,
                self.food_category_id,
                "2026-12-10"
            )

    def test_reject_invalid_category(self):

        with self.assertRaises(ValueError):

            add_expense(
                "Invalid Category",
                100,
                9999,
                "2026-12-10"
            )

    def test_reject_invalid_date(self):

        with self.assertRaises(ValueError):

            add_expense(
                "Invalid Date",
                100,
                self.food_category_id,
                "not-a-date"
            )


if __name__ == "__main__":
    unittest.main()
