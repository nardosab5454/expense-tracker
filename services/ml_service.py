
import pandas as pd

from datetime import date

from sklearn.linear_model import LinearRegression

from services.expense_service import get_all_expenses


def prepare_monthly_data():
    """
    Prepare historical monthly spending data
    for machine learning.
    """

    expenses = get_all_expenses()

    if not expenses:
        return pd.DataFrame(
            columns=["month", "total_expenses"]
        )

    df = pd.DataFrame(expenses)

    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    df["expense_date"] = pd.to_datetime(
        df["expense_date"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["amount", "expense_date"]
    )

    if df.empty:
        return pd.DataFrame(
            columns=["month", "total_expenses"]
        )

    df["month"] = (
        df["expense_date"].dt.to_period("M")
    )

    monthly_data = (
        df.groupby("month")["amount"]
        .sum()
        .reset_index()
    )

    monthly_data["month"] = (
        monthly_data["month"].astype(str)
    )

    monthly_data = monthly_data.sort_values(
        "month"
    )

    return monthly_data


def predict_next_month_spending():
    """
    Predict next month's total spending
    using linear regression.
    """

    monthly_data = prepare_monthly_data()

    if len(monthly_data) < 3:
        return {
            "prediction": None,
            "message": (
                "At least three months of expense history "
                "are required for prediction."
            )
        }

    # Convert months into numerical values.
    X = pd.DataFrame({
        "month_number": range(len(monthly_data))
    })

    y = monthly_data["total_expenses"]

    # Train the machine learning model.
    model = LinearRegression()

    model.fit(X, y)

    # Predict the next month.
    next_month = pd.DataFrame({
        "month_number": [len(monthly_data)]
    })

    prediction = model.predict(next_month)[0]

    # Spending cannot be negative.
    prediction = max(0, float(prediction))

    return {
        "prediction": round(prediction, 2),
        "message": "Prediction generated successfully."
    }


def detect_unusual_expenses():
    """
    Identify unusually large transactions
    using the IQR statistical method.

    This is anomaly detection, not a trained
    machine-learning model.
    """

    expenses = get_all_expenses()

    if not expenses:
        return pd.DataFrame()

    df = pd.DataFrame(expenses)

    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["amount"]
    )

    if df.empty:
        return pd.DataFrame()

    unusual_records = []

    for category, group in df.groupby("category"):

        if len(group) < 4:
            continue

        q1 = group["amount"].quantile(0.25)
        q3 = group["amount"].quantile(0.75)

        iqr = q3 - q1

        upper_limit = q3 + (1.5 * iqr)

        unusual = group[
            group["amount"] > upper_limit
        ]

        if not unusual.empty:
            unusual_records.append(unusual)

    if not unusual_records:
        return pd.DataFrame()

    result = pd.concat(
        unusual_records,
        ignore_index=True
    )

    return result.sort_values(
        "amount",
        ascending=False
    )


def analyze_category_patterns():
    """
    Analyze spending by category.
    """

    expenses = get_all_expenses()

    if not expenses:
        return pd.DataFrame(
            columns=["category", "total_spending", "transactions",
                     "average_spending"]
        )

    df = pd.DataFrame(expenses)

    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["amount"]
    )

    if df.empty:
        return pd.DataFrame(
            columns=["category", "total_spending", "transactions",
                     "average_spending"]
        )

    result = (
        df.groupby("category")["amount"]
        .agg(
            total_spending="sum",
            transactions="count",
            average_spending="mean"
        )
        .reset_index()
    )

    result["total_spending"] = (
        result["total_spending"].round(2)
    )

    result["average_spending"] = (
        result["average_spending"].round(2)
    )

    return result.sort_values(
        "total_spending",
        ascending=False
    )
