
import streamlit as st
import pandas as pd

from datetime import date

from services.budget_service import (
    set_budget,
    get_budget_overview,
    delete_budget
)

from services.expense_service import get_all_categories


def show_budgets():

    st.title("🎯 Budget Management")
    st.caption("Set monthly spending limits and monitor your expenses.")

    st.divider()

    selected_date = st.date_input(
        "Select Budget Month",
        value=date.today().replace(day=1)
    )

    selected_month = selected_date.strftime("%Y-%m")

    st.subheader("Create or Update Budget")

    categories = get_all_categories()

    if not categories:
        st.warning("No categories are available.")
        return

    category_map = {
        category["name"]: category["id"]
        for category in categories
    }

    with st.form("budget_form"):

        selected_category = st.selectbox(
            "Expense Category",
            list(category_map.keys())
        )

        budget_amount = st.number_input(
            "Monthly Budget Amount",
            min_value=0.01,
            value=1000.0,
            step=100.0
        )

        submitted = st.form_submit_button(
            "Save Budget",
            use_container_width=True
        )

        if submitted:
            try:
                set_budget(
                    category_map[selected_category],
                    budget_amount,
                    selected_month
                )

                st.success("Budget saved successfully.")

            except (ValueError, Exception) as error:
                st.error(f"Could not save budget: {error}")

    st.divider()

    st.subheader(f"Budget Overview — {selected_month}")

    try:
        budgets = get_budget_overview(selected_month)

    except Exception as error:
        st.error(f"Could not load budgets: {error}")
        return

    if not budgets:
        st.info(
            "No budgets have been created for this month yet."
        )
        return

    total_budget = sum(item["amount"] for item in budgets)
    total_spent = sum(item["spent"] for item in budgets)
    total_remaining = total_budget - total_spent

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Budget", f"{total_budget:,.2f}")
    col2.metric("Total Spent", f"{total_spent:,.2f}")
    col3.metric("Remaining", f"{total_remaining:,.2f}")

    st.divider()

    for budget in budgets:

        st.markdown(f"### {budget['category']}")

        st.write(
            f"Budget: {budget['amount']:,.2f} | "
            f"Spent: {budget['spent']:,.2f}"
        )

        progress = min(
            max(budget["percentage_used"] / 100, 0),
            1
        )

        st.progress(progress)

        st.write(
            f"Used: {budget['percentage_used']:.2f}%"
        )

        if budget["status"] == "Exceeded":
            st.error(
                f"Budget exceeded by "
                f"{abs(budget['remaining']):,.2f}"
            )

        elif budget["status"] == "Near Limit":
            st.warning("You are approaching your budget limit.")

        else:
            st.success(
                f"Remaining: {budget['remaining']:,.2f}"
            )

    st.divider()

    st.subheader("Budget Records")

    budget_df = pd.DataFrame(budgets)

    st.dataframe(
        budget_df[
            [
                "id",
                "category",
                "amount",
                "spent",
                "remaining",
                "percentage_used",
                "status"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("Delete Budget")

    budget_options = {
        f"{item['category']} — {item['amount']:,.2f}": item["id"]
        for item in budgets
    }

    selected_budget = st.selectbox(
        "Select a budget to delete",
        list(budget_options.keys())
    )

    confirm_delete = st.checkbox(
        "I confirm that I want to delete this budget."
    )

    if st.button("Delete Selected Budget"):
        if not confirm_delete:
            st.warning("Please confirm before deleting.")
        else:
            try:
                delete_budget(
                    budget_options[selected_budget]
                )

                st.success("Budget deleted successfully.")
                st.rerun()

            except Exception as error:
                st.error(f"Could not delete budget: {error}")
