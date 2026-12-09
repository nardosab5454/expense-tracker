
import streamlit as st

# -----------------------------------
# Application configuration
# -----------------------------------

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# -----------------------------------
# Application title
# -----------------------------------

st.title("💰 Smart Expense Tracker")

st.subheader("Manage your money. Understand your spending.")

st.divider()

# -----------------------------------
# Welcome section
# -----------------------------------

st.header("Welcome!")

st.write(
    """
    Your personal expense management application.

    This application will help you:

    - Record your daily expenses.
    - Organize transactions by category.
    - Monitor your spending habits.
    - Analyze your financial activities.
    - Manage your monthly budgets.
    - Understand future spending patterns.
    """
)

# -----------------------------------
# Initial dashboard layout
# -----------------------------------

st.subheader("Your Financial Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="Total Expenses",
        value="Not available yet"
    )

with col2:
    st.metric(
        label="Monthly Expenses",
        value="Not available yet"
    )

with col3:
    st.metric(
        label="Monthly Budget",
        value="Not configured"
    )

st.divider()

# -----------------------------------
# Application status
# -----------------------------------

st.success(
    "Smart Expense Tracker has started successfully!"
)

st.info(
    "Expense recording and financial analytics "
    "will be implemented in the upcoming phases."
)

st.caption("Smart Expense Tracker | Version 0.1.0")
