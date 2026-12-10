
import streamlit as st

from services.analytics_service import (
    get_dashboard_summary,
    get_recent_expenses,
    get_monthly_spending,
    get_category_spending
)


# ---------------------------------------
# Dashboard page
# ---------------------------------------

def show_dashboard():

    st.title("💰 Smart Expense Tracker")

    st.caption(
        "Monitor your financial activity and understand your spending."
    )

    st.divider()

    # -----------------------------------
    # Retrieve dashboard data
    # -----------------------------------

    summary = get_dashboard_summary()

    recent_expenses = get_recent_expenses(limit=5)

    monthly_data = get_monthly_spending(months=6)

    category_data = get_category_spending()

    # -----------------------------------
    # Dashboard metrics
    # -----------------------------------

    st.subheader("Financial Overview")

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            label="Total Expenses",
            value=f"{summary['total_expenses']:,.2f}"
        )

        st.metric(
            label="This Month",
            value=f"{summary['monthly_expenses']:,.2f}"
        )

    with col2:

        st.metric(
            label="Today's Expenses",
            value=f"{summary['today_expenses']:,.2f}"
        )

        st.metric(
            label="Total Transactions",
            value=f"{summary['total_transactions']:,}"
        )

    st.divider()

    # -----------------------------------
    # Recent transactions
    # -----------------------------------

    st.subheader("Recent Transactions")

    if recent_expenses.empty:

        st.info(
            "No transactions available yet. "
            "Go to Transactions and add your first expense."
        )

    else:

        st.dataframe(
            recent_expenses,
            use_container_width=True,
            hide_index=True,
            column_config={
                "id": st.column_config.NumberColumn(
                    "ID",
                    format="%d"
                ),

                "title": "Expense",

                "amount": st.column_config.NumberColumn(
                    "Amount",
                    format="%.2f"
                ),

                "expense_date": "Date",

                "description": "Description",

                "category": "Category"
            }
        )

    st.divider()

    # -----------------------------------
    # Monthly spending summary
    # -----------------------------------

    st.subheader("Monthly Spending Summary")

    if monthly_data.empty:

        st.info("No monthly spending information available.")

    else:

        st.dataframe(
            monthly_data,
            use_container_width=True,
            hide_index=True,
            column_config={
                "month": "Month",

                "total_expenses": st.column_config.NumberColumn(
                    "Total Expenses",
                    format="%.2f"
                )
            }
        )

    st.divider()

    # -----------------------------------
    # Category spending summary
    # -----------------------------------

    st.subheader("Spending by Category")

    if category_data.empty:

        st.info(
            "Category spending will appear here "
            "after you record expenses."
        )

    else:

        st.dataframe(
            category_data,
            use_container_width=True,
            hide_index=True,
            column_config={
                "category": "Category",

                "total_expenses": st.column_config.NumberColumn(
                    "Total Expenses",
                    format="%.2f"
                )
            }
        )

        # Display the highest spending category.
        highest_category = category_data.iloc[0]

        st.success(
            f"Your highest spending category is "
            f"{highest_category['category']} "
            f"({highest_category['total_expenses']:,.2f})."
        )

    st.divider()

    st.caption(
        "All dashboard figures are calculated "
        "from your recorded SQLite transactions."
    )
