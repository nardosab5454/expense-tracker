
import streamlit as st
from datetime import date, timedelta

from services.analytics_service import (
    get_date_range_summary,
    get_monthly_comparison,
    get_monthly_report,
    get_spending_trend,
    get_category_spending
)
from components.charts import show_spending_charts


def show_analytics():

    st.title("📊 Financial Analytics")
    st.caption("Understand your spending patterns using your recorded expenses.")

    st.divider()

    # Date range selection
    st.subheader("Select Analysis Period")

    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input(
            "Start Date",
            value=date.today() - timedelta(days=29)
        )

    with col2:
        end_date = st.date_input(
            "End Date",
            value=date.today()
        )

    if start_date > end_date:
        st.error("Start date cannot be after end date.")
        return

    summary = get_date_range_summary(
        start_date,
        end_date
    )

    st.divider()
    st.subheader("Spending Overview")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Total Spending",
            f"{summary['total_expenses']:,.2f}"
        )

        st.metric(
            "Average Daily Spending",
            f"{summary['average_daily_spending']:,.2f}"
        )

    with col2:
        st.metric(
            "Total Transactions",
            f"{summary['total_transactions']:,}"
        )

        st.metric(
            "Highest Spending Category",
            summary["highest_category"]
        )

    st.divider()

    # Monthly comparison
    st.subheader("Current Month vs Previous Month")

    comparison = get_monthly_comparison()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            comparison["current_month"],
            f"{comparison['current_total']:,.2f}"
        )

    with col2:
        st.metric(
            comparison["previous_month"],
            f"{comparison['previous_total']:,.2f}"
        )

    with col3:
        if comparison["percentage_change"] is None:
            change_text = "N/A"
        else:
            change_text = (
                f"{comparison['percentage_change']:+.2f}%"
            )

        st.metric(
            "Percentage Change",
            change_text
        )

    if comparison["difference"] > 0:
        st.warning("Spending increased compared with the previous month.")
    elif comparison["difference"] < 0:
        st.success("Spending decreased compared with the previous month.")
    else:
        st.info("Spending is unchanged compared with the previous month.")

    st.divider()

    # Spending trend
    st.subheader("Spending Trend")

    trend = get_spending_trend(months=6)

    st.write(f"Trend: **{trend['trend']}**")
    st.write(
        f"Change from previous month: "
        f"{trend['difference']:,.2f}"
    )

    st.divider()

    # Category report
    st.subheader("Spending by Category")

    category_data = get_category_spending()

    if category_data.empty:
        st.info("No expense records available.")
    else:
        st.dataframe(
            category_data,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # Monthly report
    st.subheader("Monthly Financial Report")

    monthly_report = get_monthly_report(months=12)

    st.dataframe(
        monthly_report,
        use_container_width=True,
        hide_index=True
    )
    st.divider()
    st.header("📈 Spending Visualizations")

    monthly_chart_data = get_monthly_spending(months=6)
    daily_chart_data = get_daily_spending(days=30)

    show_spending_charts(
        monthly_chart_data,
        category_data,
        daily_chart_data
    )

    st.caption(
        "All figures are calculated from your SQLite expense records."
    )
