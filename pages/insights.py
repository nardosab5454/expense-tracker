
import streamlit as st

from services.insights_service import generate_spending_insights


def show_insights():

    st.title("🧠 Intelligent Spending Insights")

    st.caption(
        "Automatically generated observations based on "
        "your recorded expenses and budgets."
    )

    st.divider()

    try:
        insights = generate_spending_insights()

    except Exception as error:
        st.error(f"Could not generate insights: {error}")
        return

    if not insights:
        st.info("No insights are currently available.")
        return

    st.subheader("Your Financial Insights")

    for insight in insights:

        title = insight["title"]
        message = insight["message"]
        insight_type = insight["type"]

        if insight_type == "warning":
            st.warning(f"**{title}**\n\n{message}")

        elif insight_type == "success":
            st.success(f"**{title}**\n\n{message}")

        else:
            st.info(f"**{title}**\n\n{message}")

    st.divider()

    st.caption(
        "Insights are generated from recorded transactions "
        "and budgets. They are observations, not predictions."
    )
