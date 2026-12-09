
import streamlit as st

from pages.transactions import show_transactions


# ---------------------------------------
# Application configuration
# ---------------------------------------

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)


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
        "Budgets"
    ]
)


# ---------------------------------------
# Main application pages
# ---------------------------------------

if selected_page == "Dashboard":

    st.title("💰 Smart Expense Tracker")

    st.subheader("Welcome to your financial dashboard!")

    st.info(
        "The interactive dashboard will be developed in Phase 4."
    )

    st.write(
        "Select Transactions from the sidebar "
        "to manage your expenses."
    )


elif selected_page == "Transactions":

    show_transactions()


elif selected_page == "Analytics":

    st.title("📊 Analytics")

    st.info(
        "Financial analytics will be implemented in Phase 5."
    )


elif selected_page == "Budgets":

    st.title("🎯 Budget Management")

    st.info(
        "Budget management will be implemented in Phase 7."
    )


# ---------------------------------------
# Application footer
# ---------------------------------------

st.sidebar.divider()

st.sidebar.caption(
    "Smart Expense Tracker | Version 0.3.0"
)
