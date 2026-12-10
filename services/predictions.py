
import streamlit as st

from services.ml_service import (
    predict_next_month_spending,
    detect_unusual_expenses,
    analyze_category_patterns
)


def show_predictions():

    st.title("🤖 Machine Learning & Predictions")

    st.caption(
        "Explore spending predictions, unusual transactions, "
        "and category patterns."
    )

    st.divider()

    # ---------------------------------
    # Monthly spending prediction
    # ---------------------------------

    st.subheader("Next Month Spending Prediction")

    prediction = predict_next_month_spending()

    if prediction["prediction"] is None:

        st.info(prediction["message"])

    else:

        st.metric(
            "Predicted Next Month Spending",
            f"{prediction['prediction']:,.2f}"
        )

        st.caption(
            "This is an estimate based on a linear trend "
            "in your historical monthly spending."
        )

    st.divider()

    # ---------------------------------
    # Category spending analysis
    # ---------------------------------

    st.subheader("Category Spending Patterns")

    category_data = analyze_category_patterns()

    if category_data.empty:

        st.info("Not enough expense information available.")

    else:

        st.dataframe(
            category_data,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # ---------------------------------
    # Unusual expense detection
    # ---------------------------------

    st.subheader("Unusual Expense Detection")

    unusual_data = detect_unusual_expenses()

    if unusual_data.empty:

        st.success(
            "No unusually large transactions were identified "
            "using the current detection rule."
        )

    else:

        st.warning(
            f"{len(unusual_data)} unusual transaction(s) identified."
        )

        st.dataframe(
            unusual_data[
                [
                    "id",
                    "title",
                    "amount",
                    "category",
                    "expense_date"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    st.caption(
        "Predictions are estimates, and unusual transaction "
        "flags are statistical signals. Review them before "
        "making financial decisions."
    )
