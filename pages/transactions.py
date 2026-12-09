
import sqlite3
import streamlit as st

from datetime import date

from services.expense_service import (
    add_expense,
    get_all_expenses,
    get_expense_by_id,
    update_expense,
    delete_expense,
    get_all_categories
)


# ---------------------------------------
# Page heading
# ---------------------------------------

def show_transactions():

    st.title("💳 Expense Management")

    st.write(
        "Add, view, edit, delete, and search your expenses."
    )

    st.divider()

    # Retrieve categories from database.
    categories = get_all_categories()

    if not categories:
        st.warning("No expense categories are available.")
        return

    category_names = [
        category["name"] for category in categories
    ]

    category_map = {
        category["name"]: category["id"]
        for category in categories
    }

    # Create four interface tabs.
    add_tab, view_tab, edit_tab, delete_tab = st.tabs(
        [
            "➕ Add Expense",
            "📋 View Expenses",
            "✏️ Edit Expense",
            "🗑️ Delete Expense"
        ]
    )

    # -----------------------------------
    # ADD EXPENSE
    # -----------------------------------

    with add_tab:

        st.subheader("Add a New Expense")

        with st.form("add_expense_form"):

            title = st.text_input(
                "Expense Title",
                placeholder="Example: Lunch"
            )

            amount = st.number_input(
                "Amount",
                min_value=0.01,
                value=10.00,
                step=1.00,
                format="%.2f"
            )

            category_name = st.selectbox(
                "Category",
                category_names
            )

            expense_date = st.date_input(
                "Expense Date",
                value=date.today()
            )

            description = st.text_area(
                "Description (Optional)",
                placeholder="Additional details..."
            )

            submitted = st.form_submit_button(
                "Save Expense",
                use_container_width=True
            )

            if submitted:

                try:
                    add_expense(
                        title=title,
                        amount=amount,
                        category_id=category_map[category_name],
                        expense_date=expense_date,
                        description=description
                    )

                    st.success("Expense saved successfully!")

                    st.rerun()

                except (ValueError, sqlite3.Error) as error:

                    st.error(f"Unable to save expense: {error}")

    # -----------------------------------
    # VIEW EXPENSES
    # -----------------------------------

    with view_tab:

        st.subheader("Transaction History")

        expenses = get_all_expenses()

        if not expenses:

            st.info(
                "No expenses recorded yet. "
                "Add your first expense to get started."
            )

        else:

            # Search field.
            search = st.text_input(
                "Search expenses",
                placeholder="Search by title, category or description..."
            )

            # Category filter.
            category_filter = st.selectbox(
                "Filter by Category",
                ["All Categories"] + category_names
            )

            # Optional date filters.
            col1, col2 = st.columns(2)

            with col1:
                start_date = st.date_input(
                    "From Date",
                    value=None,
                    key="filter_start_date"
                )

            with col2:
                end_date = st.date_input(
                    "To Date",
                    value=None,
                    key="filter_end_date"
                )

            filtered_expenses = []

            for expense in expenses:

                # Search filtering.
                searchable_text = " ".join([
                    expense["title"],
                    expense["category"],
                    expense["description"] or ""
                ]).casefold()

                if search and search.casefold() not in searchable_text:
                    continue

                # Category filtering.
                if (
                    category_filter != "All Categories"
                    and expense["category"] != category_filter
                ):
                    continue

                # Start date filtering.
                if (
                    start_date is not None
                    and expense["expense_date"] < start_date.isoformat()
                ):
                    continue

                # End date filtering.
                if (
                    end_date is not None
                    and expense["expense_date"] > end_date.isoformat()
                ):
                    continue

                filtered_expenses.append(expense)

            st.write(
                f"Showing {len(filtered_expenses)} transaction(s)"
            )

            if start_date and end_date and start_date > end_date:
                st.warning("Start date cannot be later than end date.")

            elif filtered_expenses:

                st.dataframe(
                    filtered_expenses,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info("No transactions match your filters.")

    # -----------------------------------
    # EDIT EXPENSE
    # -----------------------------------

    with edit_tab:

        st.subheader("Edit an Existing Expense")

        expenses = get_all_expenses()

        if not expenses:

            st.info("There are no expenses available to edit.")

        else:

            expense_options = {
                expense["id"]: expense
                for expense in expenses
            }

            selected_id = st.selectbox(
                "Select an Expense",
                list(expense_options.keys()),
                format_func=lambda expense_id: (
                    f'#{expense_id} - '
                    f'{expense_options[expense_id]["title"]} '
                    f'({expense_options[expense_id]["amount"]:.2f})'
                ),
                key="edit_expense_selection"
            )

            selected_expense = get_expense_by_id(selected_id)

            if selected_expense:

                current_category = selected_expense["category"]

                with st.form("edit_expense_form"):

                    new_title = st.text_input(
                        "Expense Title",
                        value=selected_expense["title"]
                    )

                    new_amount = st.number_input(
                        "Amount",
                        min_value=0.01,
                        value=max(
                            0.01,
                            float(selected_expense["amount"])
                        ),
                        step=1.00,
                        format="%.2f"
                    )

                    new_category = st.selectbox(
                        "Category",
                        category_names,
                        index=category_names.index(current_category)
                    )

                    new_date = st.date_input(
                        "Expense Date",
                        value=date.fromisoformat(
                            selected_expense["expense_date"]
                        )
                    )

                    new_description = st.text_area(
                        "Description",
                        value=selected_expense["description"] or ""
                    )

                    update_button = st.form_submit_button(
                        "Update Expense",
                        use_container_width=True
                    )

                    if update_button:

                        try:
                            update_expense(
                                expense_id=selected_id,
                                title=new_title,
                                amount=new_amount,
                                category_id=category_map[new_category],
                                expense_date=new_date,
                                description=new_description
                            )

                            st.success("Expense updated successfully!")

                            st.rerun()

                        except (ValueError, sqlite3.Error) as error:

                            st.error(
                                f"Unable to update expense: {error}"
                            )

    # -----------------------------------
    # DELETE EXPENSE
    # -----------------------------------

    with delete_tab:

        st.subheader("Delete an Expense")

        expenses = get_all_expenses()

        if not expenses:

            st.info("There are no expenses available to delete.")

        else:

            expense_options = {
                expense["id"]: expense
                for expense in expenses
            }

            selected_delete_id = st.selectbox(
                "Select an Expense to Delete",
                list(expense_options.keys()),
                format_func=lambda expense_id: (
                    f'#{expense_id} - '
                    f'{expense_options[expense_id]["title"]} '
                    f'({expense_options[expense_id]["amount"]:.2f})'
                ),
                key="delete_expense_selection"
            )

            selected_delete_expense = expense_options[
                selected_delete_id
            ]

            st.warning(
                f'You selected: {selected_delete_expense["title"]}'
            )

            st.write(
                f'Amount: {selected_delete_expense["amount"]:.2f}'
            )

            confirm_delete = st.checkbox(
                "I understand that this action cannot be undone.",
                key="confirm_delete_expense"
            )

            if st.button(
                "Delete Selected Expense",
                type="primary",
                disabled=not confirm_delete
            ):

                try:
                    delete_expense(selected_delete_id)

                    st.success("Expense deleted successfully!")

                    st.rerun()

                except (ValueError, sqlite3.Error) as error:

                    st.error(
                        f"Unable to delete expense: {error}"
                    )


# ---------------------------------------
# Run the transactions page
# ---------------------------------------

