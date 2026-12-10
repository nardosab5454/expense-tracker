
from datetime import date
import pandas as pd

from services.expense_service import get_all_expenses
from services.budget_service import get_budget_overview


def generate_spending_insights(today=None):
    """
    Generate spending insights using actual expense and budget data.
    """

    if today is None:
        today = date.today()

    insights = []
    expenses = get_all_expenses()

    # ---------------------------------
    # No expense data
    # ---------------------------------

    if not expenses:
        insights.append({
            "type": "info",
            "title": "No spending data yet",
            "message": (
                "Add some expenses to start receiving "
                "personalized spending insights."
            )
        })

        return insights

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
        return [{
            "type": "info",
            "title": "No valid expense data",
            "message": "Your recorded expenses could not be analyzed."
        }]

    current_month = today.strftime("%Y-%m")

    current_df = df[
        df["expense_date"].dt.strftime("%Y-%m") == current_month
    ]

    # ---------------------------------
    # Budget alerts
    # ---------------------------------

    budgets = get_budget_overview(current_month)

    if not budgets:
        insights.append({
            "type": "info",
            "title": "No monthly budgets",
            "message": (
                "Create category budgets to receive "
                "budget usage alerts."
            )
        })

    for budget in budgets:

        if budget["status"] == "Exceeded":
            insights.append({
                "type": "warning",
                "title": f"{budget['category']} budget exceeded",
                "message": (
                    f"You spent {budget['spent']:,.2f} against "
                    f"a budget of {budget['amount']:,.2f}. "
                    f"You exceeded the budget by "
                    f"{abs(budget['remaining']):,.2f}."
                )
            })

        elif budget["status"] == "Near Limit":
            insights.append({
                "type": "warning",
                "title": f"{budget['category']} budget nearly used",
                "message": (
                    f"You have used "
                    f"{budget['percentage_used']:.1f}% "
                    f"of your {budget['category']} budget."
                )
            })

    # ---------------------------------
    # Highest spending category
    # ---------------------------------

    if not current_df.empty:

        category_totals = (
            current_df.groupby("category")["amount"]
            .sum()
            .sort_values(ascending=False)
        )

        total_current = float(
            current_df["amount"].sum()
        )

        highest_category = category_totals.index[0]
        highest_amount = float(category_totals.iloc[0])

        insights.append({
            "type": "success",
            "title": "Highest spending category",
            "message": (
                f"{highest_category} is your highest spending "
                f"category this month, with spending of "
                f"{highest_amount:,.2f}."
            )
        })

        # ---------------------------------
        # Category concentration
        # ---------------------------------

        share = (highest_amount / total_current) * 100

        if share >= 50:
            insights.append({
                "type": "warning",
                "title": "High spending concentration",
                "message": (
                    f"{highest_category} accounts for "
                    f"{share:.1f}% of your spending this month. "
                    "Review this category to understand "
                    "whether adjustments are needed."
                )
            })

    else:
        insights.append({
            "type": "info",
            "title": "No expenses this month",
            "message": (
                "You have no recorded expenses for the current month."
            )
        })

    # ---------------------------------
    # Compare the last two completed months
    # ---------------------------------

    current_period = pd.Period(today, freq="M")

    latest_complete_month = current_period - 1
    previous_complete_month = current_period - 2

    df["month"] = (
        df["expense_date"].dt.to_period("M")
    )

    latest_total = float(
        df.loc[
            df["month"] == latest_complete_month,
            "amount"
        ].sum()
    )

    previous_total = float(
        df.loc[
            df["month"] == previous_complete_month,
            "amount"
        ].sum()
    )

    if previous_total > 0:

        change = (
            (latest_total - previous_total)
            / previous_total
        ) * 100

        if change >= 20:
            insights.append({
                "type": "warning",
                "title": "Monthly spending increased",
                "message": (
                    f"Your spending increased by "
                    f"{change:.1f}% from "
                    f"{previous_complete_month} to "
                    f"{latest_complete_month}."
                )
            })

        elif change <= -20:
            insights.append({
                "type": "success",
                "title": "Monthly spending decreased",
                "message": (
                    f"Your spending decreased by "
                    f"{abs(change):.1f}% from "
                    f"{previous_complete_month} to "
                    f"{latest_complete_month}."
                )
            })

        else:
            insights.append({
                "type": "info",
                "title": "Monthly spending is relatively stable",
                "message": (
                    f"Spending changed by {change:+.1f}% "
                    f"between the last two completed months."
                )
            })

    elif latest_total > 0:
        insights.append({
            "type": "info",
            "title": "Spending comparison unavailable",
            "message": (
                "There was no spending in the earlier comparison "
                "month, so a percentage change cannot be calculated."
            )
        })

    else:
        insights.append({
            "type": "info",
            "title": "Not enough monthly activity",
            "message": (
                "There is no spending in either of the last "
                "two completed months to compare."
            )
        })

    return insights
