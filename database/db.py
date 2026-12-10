
import sqlite3
from pathlib import Path


# ---------------------------------------
# Database configuration
# ---------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "expenses.db"


# ---------------------------------------
# Database connection
# ---------------------------------------

def get_connection(db_path=DB_PATH):
    """
    Create and return a SQLite database connection.
    """

    connection = sqlite3.connect(db_path)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# ---------------------------------------
# Create database tables
# ---------------------------------------

def create_tables(connection):
    """
    Create categories, expenses, and budgets tables.
    """

    # Categories table
    connection.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            is_default INTEGER NOT NULL DEFAULT 1
                CHECK (is_default IN (0, 1))
        )
    """)

    # Expenses table
    connection.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL CHECK (amount > 0),
            category_id INTEGER NOT NULL,
            expense_date TEXT NOT NULL,
            description TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (category_id)
                REFERENCES categories(id)
                ON DELETE RESTRICT
        )
    """)

    # Budgets table
    connection.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER NOT NULL,
            amount REAL NOT NULL CHECK (amount > 0),
            month TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (category_id)
                REFERENCES categories(id)
                ON DELETE RESTRICT,

            UNIQUE(category_id, month)
        )
    """)

    # Indexes for faster expense searches
    connection.execute("""
        CREATE INDEX IF NOT EXISTS idx_expenses_date
        ON expenses(expense_date)
    """)

    connection.execute("""
        CREATE INDEX IF NOT EXISTS idx_expenses_category
        ON expenses(category_id)
    """)


# ---------------------------------------
# Insert default categories
# ---------------------------------------

def seed_categories(connection):
    """
    Insert default categories if they do not exist.
    """

    default_categories = [
        "Food",
        "Transportation",
        "Education",
        "Housing",
        "Shopping",
        "Health",
        "Entertainment",
        "Other"
    ]

    for category in default_categories:

        connection.execute(
            """
            INSERT OR IGNORE INTO categories (name)
            VALUES (?)
            """,
            (category,)
        )


# ---------------------------------------
# Initialize database
# ---------------------------------------

def initialize_database(db_path=DB_PATH):
    """
    Create database tables and initialize categories.
    """

    connection = get_connection(db_path)

    try:
        create_tables(connection)
        seed_categories(connection)

        connection.commit()

    except sqlite3.Error:
        connection.rollback()
        raise

    finally:
        connection.close()


# ---------------------------------------
# Retrieve categories
# ---------------------------------------

def get_categories(db_path=DB_PATH):
    """
    Return all available expense categories.
    """

    connection = get_connection(db_path)

    try:
        cursor = connection.execute(
            """
            SELECT id, name, is_default
            FROM categories
            ORDER BY id
            """
        )

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


# ---------------------------------------
# Retrieve expenses
# ---------------------------------------

def get_expenses(db_path=DB_PATH):
    """
    Return all expenses with their category names.
    """

    connection = get_connection(db_path)

    try:
        cursor = connection.execute(
            """
            SELECT
                expenses.id,
                expenses.title,
                expenses.amount,
                expenses.expense_date,
                expenses.description,
                categories.name AS category

            FROM expenses

            JOIN categories
                ON expenses.category_id = categories.id

            ORDER BY expenses.expense_date DESC,
                     expenses.id DESC
            """
        )

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()
