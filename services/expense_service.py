
import math
import sqlite3

from datetime import date, datetime

from database.db import (
    get_connection,
    get_categories,
    get_expenses
)


# ---------------------------------------
# Input validation
# ---------------------------------------

def validate_expense(
    title,
    amount,
    category_id,
    expense_date,
    description=""
):
    """
    Validate expense information before saving.
    """

    # Validate title
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Expense title cannot be empty.")

    if len(title.strip()) > 100:
        raise ValueError("Expense title cannot exceed 100 characters.")

    # Validate amount
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        raise ValueError("Amount must be a valid number.")

    if not math.isfinite(amount):
        raise ValueError("Amount must be a finite number.")

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    # Validate category ID
    try:
        category_id = int(category_id)
    except (TypeError, ValueError):
        raise ValueError("Please select a valid category.")

    # Validate date
    try:
        if isinstance(expense_date, datetime):
            expense_date = expense_date.date()

        if isinstance(expense_date, date):
            parsed_date = expense_date
        else:
            parsed_date = date.fromisoformat(str(expense_date))

    except (TypeError, ValueError):
        raise ValueError("Please enter a valid expense date.")

    # Validate description
    if description is None:
        description = ""

    if not isinstance(description, str):
        raise ValueError("Description must be text.")

    if len(description.strip()) > 500:
        raise ValueError("Description cannot exceed 500 characters.")

    return {
        "title": title.strip(),
        "amount": amount,
        "category_id": category_id,
        "expense_date": parsed_date.isoformat(),
        "description": description.strip()
    }


# ---------------------------------------
# Add expense
# ---------------------------------------

def add_expense(
    title,
    amount,
    category_id,
    expense_date,
    description=""
):
    """
    Add a new expense to the database.
    """

    expense = validate_expense(
        title,
        amount,
        category_id,
        expense_date,
        description
    )

    connection = get_connection()

    try:
        # Check that the category exists.
        category = connection.execute(
            """
            SELECT id
            FROM categories
            WHERE id = ?
            """,
            (expense["category_id"],)
        ).fetchone()

        if category is None:
            raise ValueError("Selected category does not exist.")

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
                expense["title"],
                expense["amount"],
                expense["category_id"],
                expense["expense_date"],
                expense["description"]
            )
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ---------------------------------------
# Get all expenses
# ---------------------------------------

def get_all_expenses():
    """
    Retrieve all saved expenses.
    """

    return get_expenses()


# ---------------------------------------
# Get one expense
# ---------------------------------------

def get_expense_by_id(expense_id):
    """
    Retrieve one expense using its ID.
    """

    connection = get_connection()

    try:
        result = connection.execute(
            """
            SELECT
                expenses.id,
                expenses.title,
                expenses.amount,
                expenses.category_id,
                expenses.expense_date,
                expenses.description,
                categories.name AS category

            FROM expenses

            JOIN categories
                ON expenses.category_id = categories.id

            WHERE expenses.id = ?
            """,
            (expense_id,)
        ).fetchone()

        if result is None:
            return None

        return dict(result)

    finally:
        connection.close()


# ---------------------------------------
# Update expense
# ---------------------------------------

def update_expense(
    expense_id,
    title,
    amount,
    category_id,
    expense_date,
    description=""
):
    """
    Update an existing expense.
    """

    try:
        expense_id = int(expense_id)
    except (TypeError, ValueError):
        raise ValueError("Invalid expense ID.")

    expense = validate_expense(
        title,
        amount,
        category_id,
        expense_date,
        description
    )

    connection = get_connection()

    try:
        # Check whether the expense exists.
        existing = connection.execute(
            """
            SELECT id
            FROM expenses
            WHERE id = ?
            """,
            (expense_id,)
        ).fetchone()

        if existing is None:
            raise ValueError("Expense does not exist.")

        # Check whether the category exists.
        category = connection.execute(
            """
            SELECT id
            FROM categories
            WHERE id = ?
            """,
            (expense["category_id"],)
        ).fetchone()

        if category is None:
            raise ValueError("Selected category does not exist.")

        connection.execute(
            """
            UPDATE expenses

            SET
                title = ?,
                amount = ?,
                category_id = ?,
                expense_date = ?,
                description = ?,
                updated_at = CURRENT_TIMESTAMP

            WHERE id = ?
            """,
            (
                expense["title"],
                expense["amount"],
                expense["category_id"],
                expense["expense_date"],
                expense["description"],
                expense_id
            )
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ---------------------------------------
# Delete expense
# ---------------------------------------

def delete_expense(expense_id):
    """
    Delete an existing expense.
    """

    try:
        expense_id = int(expense_id)
    except (TypeError, ValueError):
        raise ValueError("Invalid expense ID.")

    connection = get_connection()

    try:
        result = connection.execute(
            """
            DELETE FROM expenses
            WHERE id = ?
            """,
            (expense_id,)
        )

        if result.rowcount == 0:
            raise ValueError("Expense does not exist.")

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ---------------------------------------
# Get available categories
# ---------------------------------------

def get_all_categories():
    """
    Retrieve all expense categories.
    """

    return get_categories()
