
import sqlite3
from datetime import date

from database.db import get_connection
from services.expense_service import (
    get_all_categories,
    get_all_expenses
)


def validate_budget(category_id, amount, month):
    """Validate budget information."""

    try:
        category_id = int(category_id)
        amount = float(amount)
    except (ValueError, TypeError):
        raise ValueError("Invalid category or budget amount.")

    if category_id <= 0:
        raise ValueError("Select a valid category.")

    if amount <= 0:
        raise ValueError("Budget amount must be greater than zero.")

    if not month or len(month) != 7:
        raise ValueError("Month must use YYYY-MM format.")

    try:
        date.fromisoformat(month + "-01")
    except ValueError:
        raise ValueError("Invalid month. Use YYYY-MM.")

    return category_id, amount, month


def set_budget(category_id, amount, month):
    """
    Create a budget or update the existing budget
    for the same category and month.
    """

    category_id, amount, month = validate_budget(
        category_id, amount, month
    )

    categories = get_all_categories()

    if not any(c["id"] == category_id for c in categories):
        raise ValueError("Selected category does not exist.")

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO budgets (category_id, amount, month)
            VALUES (?, ?, ?)
            ON CONFLICT(category_id, month)
            DO UPDATE SET
                amount = excluded.amount,
                updated_at = CURRENT_TIMESTAMP
            """,
            (category_id, amount, month)
        )

        connection.commit()

    except sqlite3.Error:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_budget_overview(month=None):
    """
    Return budgets, actual spending, remaining amounts,
    and budget usage percentages for a month.
    """

    if month is None:
        month = date.today().strftime("%Y-%m")

    try:
        date.fromisoformat(month + "-01")
    except (ValueError, TypeError):
        raise ValueError("Invalid month. Use YYYY-MM.")

    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT
                budgets.id,
                budgets.category_id,
                categories.name AS category,
                budgets.amount,
                budgets.month
            FROM budgets
            JOIN categories
                ON budgets.category_id = categories.id
            WHERE budgets.month = ?
            ORDER BY categories.name
            """,
            (month,)
        ).fetchall()

        budgets = [dict(row) for row in rows]

    finally:
        connection.close()

    expenses = get_all_expenses()

    for budget in budgets:
        spent = sum(
            float(expense["amount"])
            for expense in expenses
            if expense["category"] == budget["category"]
            and expense["expense_date"].startswith(month)
        )

        budget_amount = float(budget["amount"])
        remaining = budget_amount - spent
        percentage = (spent / budget_amount) * 100

        if percentage >= 100:
            status = "Exceeded"
        elif percentage >= 80:
            status = "Near Limit"
        else:
            status = "Within Budget"

        budget["spent"] = round(spent, 2)
        budget["remaining"] = round(remaining, 2)
        budget["percentage_used"] = round(percentage, 2)
        budget["status"] = status

    return budgets


def delete_budget(budget_id):
    """Delete a budget using its ID."""

    try:
        budget_id = int(budget_id)
    except (ValueError, TypeError):
        raise ValueError("Invalid budget ID.")

    if budget_id <= 0:
        raise ValueError("Invalid budget ID.")

    connection = get_connection()

    try:
        cursor = connection.execute(
            "DELETE FROM budgets WHERE id = ?",
            (budget_id,)
        )

        if cursor.rowcount == 0:
            raise ValueError("Budget not found.")

        connection.commit()

    except (sqlite3.Error, ValueError):
        connection.rollback()
        raise

    finally:
        connection.close()
