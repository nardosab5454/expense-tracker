
import pandas as pd

from datetime import date

from services.expense_service import get_all_expenses


# ---------------------------------------
# Prepare expense data
# ---------------------------------------

def get_expense_dataframe():
    """
    Retrieve expenses and convert them into a Pandas DataFrame.
    """

    expenses = get_all_expenses()

    columns = [
        "id",
        "title",
        "amount",
        "expense_date",
        "description",
        "category"
    ]

    df = pd.DataFrame(expenses, columns=columns)

    if df.empty:
        return df

    # Convert amounts into numeric values.
    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    # Convert dates into Pandas datetime values.
    df["expense_date"] = pd.to_datetime(
        df["expense_date"],
        errors="coerce"
    )

    # Remove records with invalid dates or amounts.
    df = df.dropna(
        subset=["amount", "expense_date"]
    )

    return df


# ---------------------------------------
# Dashboard summary
# ---------------------------------------

def get_dashboard_summary(today=None):
    """
    Calculate the main dashboard metrics.
    """

    if today is None:
        today = date.today()

    df = get_expense_dataframe()

    if df.empty:
        return {
            "total_expenses": 0.0,
            "monthly_expenses": 0.0,
            "today_expenses": 0.0,
            "total_transactions": 0
        }

    current_month = today.strftime("%Y-%m")
    current_date = today.isoformat()

    month_mask = (
        df["expense_date"].dt.strftime("%Y-%m")
        == current_month
    )

    today_mask = (
        df["expense_date"].dt.strftime("%Y-%m-%d")
        == current_date
    )

    return {
        "total_expenses": round(
            float(df["amount"].sum()), 2
        ),

        "monthly_expenses": round(
            float(df.loc[month_mask, "amount"].sum()), 2
        ),

        "today_expenses": round(
            float(df.loc[today_mask, "amount"].sum()), 2
        ),

        "total_transactions": int(len(df))
    }


# ---------------------------------------
# Recent transactions
# ---------------------------------------

def get_recent_expenses(limit=5):
    """
    Return the most recent expense records.
    """

    if limit < 1:
        raise ValueError("Limit must be greater than zero.")

    df = get_expense_dataframe()

    if df.empty:
        return df

    df = df.sort_values(
        by=["expense_date", "id"],
        ascending=[False, False]
    )

    df = df.head(limit).copy()

    df["expense_date"] = (
        df["expense_date"].dt.strftime("%Y-%m-%d")
    )

    return df


# ---------------------------------------
# Monthly spending summary
# ---------------------------------------


def get_monthly_spending(months=6, today=None):
    """
    Calculate monthly expenses for the last
    specified number of calendar months.
    """

    if months < 1:
        raise ValueError("Months must be greater than zero.")

    if today is None:
        today = date.today()

    df = get_expense_dataframe()

    current_period = pd.Period(today, freq="M")

    periods = pd.period_range(
        end=current_period,
        periods=months,
        freq="M"
    )

    result = pd.DataFrame({
        "month": periods.astype(str),
        "total_expenses": 0.0
    })

    if df.empty:
        return result

    df = df.copy()

    df["month"] = (
        df["expense_date"].dt.to_period("M").astype(str)
    )

    monthly_totals = (
        df.groupby("month", as_index=False)["amount"]
        .sum()
        .rename(columns={"amount": "total_expenses"})
    )

    result = result.drop(columns=["total_expenses"])

    result = result.merge(
        monthly_totals,
        on="month",
        how="left"
    )

    result["total_expenses"] = (
        result["total_expenses"]
        .fillna(0)
        .round(2)
    )

    return result[["month", "total_expenses"]]


# ---------------------------------------
# Category spending summary
# ---------------------------------------

def get_category_spending():
    """
    Calculate total expenses for each category.
    """

    df = get_expense_dataframe()

    if df.empty:
        return pd.DataFrame(
            columns=["category", "total_expenses"]
        )

    result = (
        df.groupby("category", as_index=False)["amount"]
        .sum()
    )

    result = result.rename(
        columns={
            "amount": "total_expenses"
        }
    )

    result["total_expenses"] = (
        result["total_expenses"].round(2)
    )

    result = result.sort_values(
        by="total_expenses",
        ascending=False
    )

    return result


def get_date_range_summary(start_date, end_date):
    """
    Calculate spending statistics for a selected date range.
    Average daily spending uses every calendar day in the range,
    including days with no recorded expenses.
    """

    if start_date > end_date:
        raise ValueError("Start date cannot be after end date.")

    df = get_expense_dataframe()

    if df.empty:
        return {
            "total_expenses": 0.0,
            "average_daily_spending": 0.0,
            "total_transactions": 0,
            "highest_category": "None"
        }

    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date)

    filtered = df[
        (df["expense_date"] >= start) &
        (df["expense_date"] < end + pd.Timedelta(days=1))
    ]

    total = float(filtered["amount"].sum())

    number_of_days = (end_date - start_date).days + 1

    if filtered.empty:
        highest_category = "None"
    else:
        category_totals = (
            filtered.groupby("category")["amount"].sum()
        )
        highest_category = category_totals.idxmax()

    return {
        "total_expenses": round(total, 2),
        "average_daily_spending": round(
            total / number_of_days, 2
        ),
        "total_transactions": int(len(filtered)),
        "highest_category": highest_category
    }


def get_monthly_comparison(today=None):
    """
    Compare spending in the current month with the previous month.
    """

    if today is None:
        today = date.today()

    df = get_expense_dataframe()

    current_period = pd.Period(today, freq="M")
    previous_period = current_period - 1

    if df.empty:
        current_total = 0.0
        previous_total = 0.0
    else:
        df = df.copy()
        df["month"] = df["expense_date"].dt.to_period("M")

        current_total = float(
            df.loc[
                df["month"] == current_period,
                "amount"
            ].sum()
        )

        previous_total = float(
            df.loc[
                df["month"] == previous_period,
                "amount"
            ].sum()
        )

    difference = current_total - previous_total

    if previous_total > 0:
        percentage_change = (
            difference / previous_total
        ) * 100
    else:
        percentage_change = None

    return {
        "current_month": str(current_period),
        "previous_month": str(previous_period),
        "current_total": round(current_total, 2),
        "previous_total": round(previous_total, 2),
        "difference": round(difference, 2),
        "percentage_change": (
            round(percentage_change, 2)
            if percentage_change is not None
            else None
        )
    }


def get_monthly_report(months=12, today=None):
    """
    Return a monthly report with totals and transaction counts.
    Includes months with zero expenses.
    """

    if months < 1:
        raise ValueError("Months must be greater than zero.")

    if today is None:
        today = date.today()

    monthly_data = get_monthly_spending(
        months=months,
        today=today
    )

    df = get_expense_dataframe()

    if df.empty:
        monthly_data["transactions"] = 0
        monthly_data["average_transaction"] = 0.0
        return monthly_data

    df = df.copy()
    df["month"] = df["expense_date"].dt.to_period("M").astype(str)

    counts = (
        df.groupby("month")
        .size()
        .rename("transactions")
    )

    averages = (
        df.groupby("month")["amount"]
        .mean()
        .rename("average_transaction")
    )

    report = monthly_data.merge(
        counts,
        on="month",
        how="left"
    )

    report = report.merge(
        averages,
        on="month",
        how="left"
    )

    report["transactions"] = (
        report["transactions"].fillna(0).astype(int)
    )

    report["average_transaction"] = (
        report["average_transaction"].fillna(0).round(2)
    )

    return report


def get_spending_trend(months=6, today=None):
    """
    Identify whether spending is increasing, decreasing,
    or remaining stable compared with the previous month.
    """

    report = get_monthly_spending(
        months=months,
        today=today
    )

    if len(report) < 2:
        return {
            "trend": "Insufficient data",
            "difference": 0.0
        }

    previous = float(
        report.iloc[-2]["total_expenses"]
    )

    current = float(
        report.iloc[-1]["total_expenses"]
    )

    difference = current - previous

    if difference > 0:
        trend = "Increasing"
    elif difference < 0:
        trend = "Decreasing"
    else:
        trend = "Stable"

    return {
        "trend": trend,
        "difference": round(difference, 2)
    }

def get_daily_spending(days=30, today=None):
    """
    Return daily spending for the requested number of days,
    including days with no recorded expenses.
    """

    if days < 1:
        raise ValueError("Days must be greater than zero.")

    if today is None:
        today = date.today()

    end_date = pd.Timestamp(today)
    dates = pd.date_range(
        end=end_date,
        periods=days,
        freq="D"
    )

    result = pd.DataFrame({"date": dates})

    df = get_expense_dataframe()

    if df.empty:
        result["total_expenses"] = 0.0
        return result

    df = df.copy()
    df["date"] = df["expense_date"].dt.normalize()

    daily_totals = (
        df.groupby("date")["amount"]
        .sum()
        .rename("total_expenses")
    )

    result = result.merge(
        daily_totals,
        on="date",
        how="left"
    )

    result["total_expenses"] = (
        result["total_expenses"]
        .fillna(0)
        .round(2)
    )

    return result

