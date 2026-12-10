
import unittest
from unittest.mock import patch

from datetime import date

from services.analytics_service import (
    get_dashboard_summary,
    get_recent_expenses,
    get_monthly_spending,
    get_category_spending
)


class TestAnalyticsService(unittest.TestCase):

    def setUp(self):

        # Clearly identified test transactions.
        self.test_expenses = [
            {
                "id": 1,
                "title": "Test Lunch",
                "amount": 150.0,
                "expense_date": "2026-12-10",
                "description": "Test data",
                "category": "Food"
            },
            {
                "id": 2,
                "title": "Test Transport",
                "amount": 50.0,
                "expense_date": "2026-12-09",
                "description": "Test data",
                "category": "Transportation"
            },
            {
                "id": 3,
                "title": "Test Book",
                "amount": 100.0,
                "expense_date": "2026-11-15",
                "description": "Test data",
                "category": "Education"
            }
        ]

        self.patcher = patch(
            "services.analytics_service.get_all_expenses",
            return_value=self.test_expenses
        )

        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()

    def test_dashboard_summary(self):

        result = get_dashboard_summary(
            today=date(2026, 12, 10)
        )

        self.assertEqual(result["total_expenses"], 300.0)
        self.assertEqual(result["monthly_expenses"], 200.0)
        self.assertEqual(result["today_expenses"], 150.0)
        self.assertEqual(result["total_transactions"], 3)

    def test_recent_expenses(self):

        result = get_recent_expenses(limit=2)

        self.assertEqual(len(result), 2)
        self.assertEqual(result.iloc[0]["title"], "Test Lunch")

    def test_monthly_spending(self):

        result = get_monthly_spending(
            months=2,
            today=date(2026, 12, 10)
        )

        self.assertEqual(len(result), 2)

        december = result[
            result["month"] == "2026-12"
        ].iloc[0]

        november = result[
            result["month"] == "2026-11"
        ].iloc[0]

        self.assertEqual(december["total_expenses"], 200.0)
        self.assertEqual(november["total_expenses"], 100.0)

    def test_category_spending(self):

        result = get_category_spending()

        self.assertEqual(len(result), 3)

        highest = result.iloc[0]

        self.assertEqual(highest["category"], "Food")
        self.assertEqual(highest["total_expenses"], 150.0)

    def test_empty_database(self):

        with patch(
            "services.analytics_service.get_all_expenses",
            return_value=[]
        ):

            result = get_dashboard_summary(
                today=date(2026, 12, 10)
            )

            self.assertEqual(result["total_expenses"], 0.0)
            self.assertEqual(result["monthly_expenses"], 0.0)
            self.assertEqual(result["today_expenses"], 0.0)
            self.assertEqual(result["total_transactions"], 0)

    def test_invalid_month_count(self):

        with self.assertRaises(ValueError):
            get_monthly_spending(months=0)


if __name__ == "__main__":
    unittest.main()
