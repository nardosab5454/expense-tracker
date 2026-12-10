from pages.analytics import show_analytics
import streamlit as st

from pages.dashboard import show_dashboard
from pages.transactions import show_transactions
from pages.budgets import show_budgets
from database.db import initialize_database
from pages.insights import show_insights
from pages.predictions import show_predictions

# ---------------------------------------
# Application configuration
# ---------------------------------------

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)

initialize_database()

# ---------------------------------------
# Sidebar navigation
# ---------------------------------------

st.sidebar.title("💰 Expense Tracker")

st.sidebar.caption("Personal Finance Management")

selected_page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Transactions",
        "Analytics",
        "Budgets",
        "Insights"
        "Predictions"
    ]
)


# ---------------------------------------
# Main application pages
# ---------------------------------------

if selected_page == "Dashboard":

    show_dashboard()


elif selected_page == "Transactions":

    show_transactions()


elif selected_page == "Analytics":

    st.title("📊 Analytics")

    st.info(
        "Detailed financial analytics will be "
        "implemented in Phase 5."
    )


elif selected_page == "Budgets":
    show_budgets()

elif selected_page == "Insights":
    show_insights()
elif selected_page == "Predictions":
    show_predictions()    


# ---------------------------------------
# Sidebar footer
# ---------------------------------------

st.sidebar.divider()

st.sidebar.caption(
    "Smart Expense Tracker | Version 0.4.0"
)
