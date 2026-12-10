
import matplotlib.pyplot as plt
import streamlit as st


def show_monthly_chart(data):
    """Display monthly spending as a bar chart."""

    if data.empty:
        st.info("No monthly spending data available.")
        return

    fig, ax = plt.subplots(figsize=(9, 4))

    ax.bar(
        data["month"],
        data["total_expenses"]
    )

    ax.set_title("Monthly Spending")
    ax.set_xlabel("Month")
    ax.set_ylabel("Total Expenses")
    ax.tick_params(axis="x", rotation=45)

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def show_category_donut_chart(data):
    """Display category spending as a donut chart."""

    if data.empty:
        st.info("No category spending data available.")
        return

    fig, ax = plt.subplots(figsize=(7, 5))

    ax.pie(
        data["total_expenses"],
        labels=data["category"],
        autopct="%1.1f%%",
        startangle=90,
        wedgeprops={"width": 0.4}
    )

    ax.set_title("Spending Distribution by Category")

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def show_daily_chart(data):
    """Display daily spending as a line chart."""

    if data.empty:
        st.info("No daily spending data available.")
        return

    fig, ax = plt.subplots(figsize=(9, 4))

    ax.plot(
        data["date"],
        data["total_expenses"],
        marker="o"
    )

    ax.set_title("Daily Spending Trend")
    ax.set_xlabel("Date")
    ax.set_ylabel("Total Expenses")
    ax.tick_params(axis="x", rotation=45)

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def show_category_bar_chart(data):
    """Compare spending amounts across categories."""

    if data.empty:
        st.info("No category spending data available.")
        return

    sorted_data = data.sort_values(
        by="total_expenses",
        ascending=True
    )

    fig, ax = plt.subplots(figsize=(9, 5))

    ax.barh(
        sorted_data["category"],
        sorted_data["total_expenses"]
    )

    ax.set_title("Expenses by Category")
    ax.set_xlabel("Total Expenses")
    ax.set_ylabel("Category")

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def show_spending_charts(monthly_data, category_data, daily_data):
    """Display all four spending charts."""

    st.subheader("Monthly Spending")
    show_monthly_chart(monthly_data)

    st.divider()
    st.subheader("Category Spending Distribution")
    show_category_donut_chart(category_data)

    st.divider()
    st.subheader("Daily Spending Trend")
    show_daily_chart(daily_data)

    st.divider()
    st.subheader("Category Comparison")
    show_category_bar_chart(category_data)
