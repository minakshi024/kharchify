
import streamlit as st
import pandas as pd
import plotly.express as px
from export_powerbi import export_powerbi_data
from datetime import date

from src.storage import (
    load_expenses,
    save_expense,
    update_expense,
    delete_expense,
    load_budgets,
    save_budget
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Kharchify | Expense Tracker",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# --------------------------------------------------
# CONSTANTS
# --------------------------------------------------

CATEGORIES = [
    "Food",
    "Travel",
    "Shopping",
    "Education",
    "Entertainment",
    "Bills",
    "Other"
]

TRANSACTION_TYPES = ["Expense", "Refund"]

EMPTY_EXPENSES = pd.DataFrame(
    columns=[
        "Expense_ID",
        "Date",
        "Category",
        "Amount",
        "Description",
        "Transaction_Type"
    ]
)


# --------------------------------------------------
# CUSTOM DARK BLUE THEME
# --------------------------------------------------

st.markdown("""
<style>
    :root {
        --background: #0B1220;
        --surface: #111C2E;
        --card: #17263D;
        --accent: #3B82F6;
        --accent-light: #60A5FA;
        --text: #F8FAFC;
        --muted: #94A3B8;
        --border: #293B55;
    }

    .stApp {
        background: var(--background);
        color: var(--text);
    }

    .block-container {
        max-width: 1320px;
        padding-top: 1.7rem;
        padding-bottom: 3rem;
    }

    header[data-testid="stHeader"] {
        background: rgba(11, 18, 32, 0.92);
    }

    h1, h2, h3 {
        color: var(--text) !important;
        letter-spacing: -0.02em;
    }

    p, label, .stMarkdown, [data-testid="stCaptionContainer"] {
        color: #CBD5E1;
    }

    /* Top navigation */
    div[role="radiogroup"] {
        gap: 0.45rem;
        background: #111C2E;
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 0.45rem;
    }

    div[role="radiogroup"] label {
        background: transparent;
        border-radius: 8px;
        padding: 0.45rem 0.9rem;
        color: #CBD5E1 !important;
    }

    div[role="radiogroup"] label:has(input:checked) {
        background: #243D60;
        color: #FFFFFF !important;
    }

    div[role="radiogroup"] label p {
        color: inherit !important;
        font-weight: 600;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 1.1rem 1.2rem;
    }

    [data-testid="stMetricLabel"] {
        color: var(--muted) !important;
    }

    [data-testid="stMetricValue"] {
        color: var(--accent-light) !important;
        font-weight: 700;
    }

    /* Forms */
    [data-testid="stForm"] {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 1.25rem;
    }

    /* Buttons */
    .stButton > button,
    .stFormSubmitButton > button {
        background: var(--accent);
        color: white;
        border: 1px solid var(--accent);
        border-radius: 9px;
        padding: 0.55rem 1rem;
        font-weight: 600;
    }

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {
        background: #2563EB;
        border-color: #2563EB;
        color: white;
    }

    /* Inputs */
    .stTextInput input,
    .stNumberInput input,
    .stDateInput input {
        background: #17263D;
        color: var(--text);
        border-radius: 8px;
    }

    /* Tables */
    [data-testid="stDataFrame"] {
        border: 1px solid var(--border);
        border-radius: 10px;
        overflow: hidden;
    }

    hr {
        border-color: var(--border);
    }

    .kharchify-subtitle {
        color: #94A3B8;
        margin-top: -0.7rem;
        margin-bottom: 1.2rem;
    }

    @media (max-width: 700px) {
        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }

        div[role="radiogroup"] {
            flex-wrap: wrap;
        }
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# BUDGET FUNCTIONS
# --------------------------------------------------




# --------------------------------------------------
# EXPENSE FUNCTIONS
# --------------------------------------------------

def load_expenses_safely():
    """Load and normalize expense records."""

    expenses = load_expenses()

    if expenses is None or expenses.empty:
        return EMPTY_EXPENSES.copy()

    expenses = expenses.copy()

    # Support older CSV files.
    if "Transaction_Type" not in expenses.columns:
        expenses["Transaction_Type"] = "Expense"

    expenses["Transaction_Type"] = (
        expenses["Transaction_Type"]
        .fillna("Expense")
        .astype(str)
        .str.strip()
        .str.title()
    )

    expenses["Transaction_Type"] = (
        expenses["Transaction_Type"]
        .where(
            expenses["Transaction_Type"].isin(TRANSACTION_TYPES),
            "Expense"
        )
    )

    # Ensure all required columns exist.
    for column in EMPTY_EXPENSES.columns:
        if column not in expenses.columns:
            expenses[column] = ""

    expenses["Date"] = pd.to_datetime(
        expenses["Date"],
        errors="coerce"
    )

    expenses["Category"] = (
        expenses["Category"]
        .fillna("Other")
        .astype(str)
    )

    expenses["Description"] = (
        expenses["Description"]
        .fillna("")
        .astype(str)
    )

    expenses["Amount"] = pd.to_numeric(
        expenses["Amount"],
        errors="coerce"
    ).fillna(0.0)

    return expenses


def add_net_amount(df):
    """
    Expenses are positive.
    Refunds are negative.
    """

    result = df.copy()

    result["Net_Amount"] = result["Amount"]

    result.loc[
        result["Transaction_Type"] == "Refund",
        "Net_Amount"
    ] *= -1

    return result


# --------------------------------------------------
# CHART STYLING
# --------------------------------------------------

def style_plot(fig):
    """Apply dark blue styling to Plotly charts."""

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111C2E",
        plot_bgcolor="#111C2E",
        font=dict(color="#E2E8F0"),
        title_font=dict(
            size=18,
            color="#F8FAFC"
        ),
        margin=dict(
            l=20,
            r=20,
            t=55,
            b=20
        ),
        legend_title_text=""
    )

    return fig


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

expenses = load_expenses_safely()

expenses = add_net_amount(expenses)


# --------------------------------------------------
# APPLICATION HEADER
# --------------------------------------------------

header_left, header_right = st.columns([3, 1])

with header_left:

    st.markdown("# Kharchify")

    st.markdown(
        '<div class="kharchify-subtitle">'
        'A clearer view of where your money goes.'
        '</div>',
        unsafe_allow_html=True
    )

with header_right:

    st.markdown(
        "<div style='text-align:right;color:#94A3B8;"
        "padding-top:1.2rem;font-size:0.9rem;'>"
        "PERSONAL FINANCE"
        "</div>",
        unsafe_allow_html=True
    )


# --------------------------------------------------
# HORIZONTAL NAVIGATION
# --------------------------------------------------

page = st.radio(
    "Main navigation",
    [
        "Dashboard",
        "Add Expense",
        "Transactions",
        "Analytics",
        "Budget"
    ],
    horizontal=True,
    label_visibility="collapsed",
    key="main_navigation"
)

st.write("")


# --------------------------------------------------
# DASHBOARD PAGE
# --------------------------------------------------

if page == "Dashboard":

    st.subheader("Overview")
    st.caption("Your spending at a glance.")

    if expenses.empty:

        st.info(
            "No transactions yet. Add your first transaction."
        )

    else:

        # Total net spending.
        total_spent = float(
            expenses["Net_Amount"].sum()
        )

        transaction_count = len(expenses)

        # Current month.
        current_month = date.today().strftime("%Y-%m")

        this_month_expenses = expenses[
            expenses["Date"].dt.strftime("%Y-%m") == current_month
        ]

        month_spent = float(
            this_month_expenses["Net_Amount"].sum()
        )

        # Budget.
        budget_data = load_budgets()

        current_budget_data = budget_data[
            budget_data["Month"] == current_month
        ]

        current_budget = (
            float(current_budget_data.iloc[0]["Budget"])
            if not current_budget_data.empty
            else 0.0
        )

        remaining = (
            current_budget - month_spent
            if current_budget
            else None
        )

        # Metrics.
        metric1, metric2, metric3, metric4 = st.columns(4)

        metric1.metric(
            "Total Spent",
            f"₹{total_spent:,.2f}"
        )

        metric2.metric(
            "This Month",
            f"₹{month_spent:,.2f}"
        )

        metric3.metric(
            "Transactions",
            f"{transaction_count:,}"
        )

        metric4.metric(
            "Budget Remaining",
            f"₹{remaining:,.2f}"
            if remaining is not None
            else "Not set"
        )

        st.write("")

        left_chart, right_chart = st.columns(2)

        # Category chart.
        with left_chart:

            category_data = (
                expenses.groupby(
                    "Category",
                    as_index=False
                )["Net_Amount"]
                .sum()
                .sort_values(
                    "Net_Amount",
                    ascending=False
                )
            )

            # Pie charts cannot represent negative values.
            category_data = category_data[
                category_data["Net_Amount"] > 0
            ]

            if not category_data.empty:

                category_fig = px.pie(
                    category_data,
                    names="Category",
                    values="Net_Amount",
                    hole=0.62,
                    title="Net Spending by Category"
                )

                category_fig.update_traces(
                    textposition="inside",
                    textinfo="percent"
                )

                st.plotly_chart(
                    style_plot(category_fig),
                    use_container_width=True
                )

            else:

                st.info(
                    "No positive net spending to display by category."
                )

        # Daily trend.
        with right_chart:

            daily_data = expenses.dropna(
                subset=["Date"]
            ).copy()

            daily_data["Day"] = (
                daily_data["Date"].dt.strftime("%Y-%m-%d")
            )

            daily_data = (
                daily_data.groupby(
                    "Day",
                    as_index=False
                )["Net_Amount"]
                .sum()
                .sort_values("Day")
            )

            trend_fig = px.line(
                daily_data,
                x="Day",
                y="Net_Amount",
                markers=True,
                title="Daily Net Spending Trend"
            )

            trend_fig.update_traces(
                line=dict(
                    color="#60A5FA",
                    width=3
                ),
                marker=dict(size=7)
            )

            trend_fig.update_layout(
                yaxis_title="Net Spending (₹)"
            )

            st.plotly_chart(
                style_plot(trend_fig),
                use_container_width=True
            )

        # Recent transactions.
        st.subheader("Recent Transactions")

        recent = expenses.sort_values(
            "Date",
            ascending=False
        ).head(5).copy()

        recent["Date"] = recent["Date"].dt.strftime(
            "%d %b %Y"
        )

        recent["Amount"] = recent.apply(
            lambda row: (
                f"-₹{row['Amount']:,.2f}"
                if row["Transaction_Type"] == "Refund"
                else f"₹{row['Amount']:,.2f}"
            ),
            axis=1
        )

        st.dataframe(
            recent[
                [
                    "Date",
                    "Category",
                    "Transaction_Type",
                    "Description",
                    "Amount"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )


# --------------------------------------------------
# ADD EXPENSE PAGE
# --------------------------------------------------

elif page == "Add Expense":

    st.subheader("Add a new transaction")

    st.caption(
        "Record an expense or a refund to keep your records updated."
    )

    with st.form(
        "expense_form",
        clear_on_submit=True
    ):

        col1, col2 = st.columns(2)

        with col1:

            expense_date = st.date_input(
                "Date",
                value=date.today()
            )

            category = st.selectbox(
                "Category",
                CATEGORIES
            )

            transaction_type = st.selectbox(
                "Transaction Type",
                TRANSACTION_TYPES
            )

        with col2:

            amount = st.number_input(
                "Amount (₹)",
                min_value=0.01,
                step=1.0,
                format="%.2f"
            )

            description = st.text_input(
                "Description",
                placeholder="e.g. Lunch, bus fare, refund..."
            )

        submitted = st.form_submit_button(
            "Save Transaction",
            use_container_width=True
        )

    

    if submitted:

        if not category or not str(category).strip():
            st.error("Please select a category.")

        elif not description or not str(description).strip():
            st.error("Please enter a description.")

        elif amount <= 0:
            st.error("Amount must be greater than zero.")

        elif transaction_type not in ["Expense", "Refund"]:
            st.error("Invalid transaction type.")

        else:
            try:
                save_expense(
                    expense_date,
                    category,
                    amount,
                    str(description).strip(),
                    transaction_type
                )

                try:
                    export_powerbi_data()
                except Exception as e:
                    st.warning(
                        f"Transaction saved, but Power BI export failed: {e}"
                    )

                st.success(
                    f"{transaction_type} saved successfully."
                )

                st.rerun()

            except Exception as e:
                st.error(f"Could not save transaction: {e}")


# --------------------------------------------------
# TRANSACTIONS PAGE
# --------------------------------------------------

elif page == "Transactions":

    st.subheader("Transactions")

    st.caption(
        "Search, filter, edit or delete your recorded transactions."
    )

    if expenses.empty:

        st.info(
            "You haven't added any transactions yet."
        )

    else:

        filter1, filter2, filter3 = st.columns(3)

        with filter1:

            search_text = st.text_input(
                "Search description",
                placeholder="Search..."
            )

        with filter2:

            category_filter = st.selectbox(
                "Category",
                ["All"] + CATEGORIES
            )

        with filter3:

            month_options = sorted(
                expenses["Date"]
                .dropna()
                .dt.strftime("%Y-%m")
                .unique(),
                reverse=True
            )

            month_filter = st.selectbox(
                "Month",
                ["All"] + list(month_options)
            )

        filtered = expenses.copy()

        if search_text:

            filtered = filtered[
                filtered["Description"].str.contains(
                    search_text,
                    case=False,
                    na=False
                )
            ]

        if category_filter != "All":

            filtered = filtered[
                filtered["Category"] == category_filter
            ]

        if month_filter != "All":

            filtered = filtered[
                filtered["Date"].dt.strftime("%Y-%m")
                == month_filter
            ]

        # Net spending for filtered transactions.
        filtered_spending = float(
            filtered["Net_Amount"].sum()
        )

        st.metric(
            "Filtered Net Spending",
            f"₹{filtered_spending:,.2f}"
        )

        table = filtered.copy()

        table["Date"] = table["Date"].dt.strftime(
            "%Y-%m-%d"
        )

        table["Amount"] = table.apply(
            lambda row: (
                f"-₹{row['Amount']:,.2f}"
                if row["Transaction_Type"] == "Refund"
                else f"₹{row['Amount']:,.2f}"
            ),
            axis=1
        )

        st.dataframe(
            table[
                [
                    "Date",
                    "Category",
                    "Transaction_Type",
                    "Description",
                    "Amount"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.markdown("#### Manage a transaction")

        valid_indices = filtered.index[
            filtered["Date"].notna()
        ].tolist()

        if valid_indices:

            selected_index = st.selectbox(
                "Choose a transaction",
                valid_indices,
                format_func=lambda idx: (
                    f"{filtered.loc[idx, 'Date'].date()} · "
                    f"{filtered.loc[idx, 'Transaction_Type']} · "
                    f"{filtered.loc[idx, 'Category']} · "
                    f"₹{filtered.loc[idx, 'Amount']:.2f} · "
                    f"{filtered.loc[idx, 'Description'][:30]}"
                )
            )

            selected = expenses.loc[selected_index]

            with st.form("edit_expense_form"):

                edit_col1, edit_col2 = st.columns(2)

                with edit_col1:

                    new_date = st.date_input(
                        "Date",
                        value=selected["Date"].date()
                    )

                    current_category = (
                        selected["Category"]
                        if selected["Category"] in CATEGORIES
                        else "Other"
                    )

                    new_category = st.selectbox(
                        "Category",
                        CATEGORIES,
                        index=CATEGORIES.index(
                            current_category
                        )
                    )

                    current_type = selected["Transaction_Type"]

                    new_type = st.selectbox(
                        "Transaction Type",
                        TRANSACTION_TYPES,
                        index=TRANSACTION_TYPES.index(
                            current_type
                        )
                    )

                with edit_col2:

                    new_amount = st.number_input(
                        "Amount (₹)",
                        min_value=0.01,
                        value=max(
                            float(selected["Amount"]),
                            0.01
                        ),
                        step=1.0
                    )

                    new_description = st.text_input(
                        "Description",
                        value=str(selected["Description"])
                    )

                update_clicked = st.form_submit_button(
                    "Update transaction"
                )

            if update_clicked:

                try:
                    update_expense(
                        int(selected["Expense_ID"]),
                        new_date,
                        new_category,
                        new_amount,
                        str(new_description),
                        new_type
                    )

                except Exception as e:
                    st.error(f"Could not update transaction: {e}")

                else:
                    try:
                        export_powerbi_data()
                    except Exception as e:
                        st.warning(
                            f"Transaction updated, but Power BI export failed: {e}"
                        )

                    st.success("Transaction updated successfully.")
                    st.rerun()

            confirm_delete = st.checkbox(
                "I understand that deleting this transaction is permanent."
            )

            if st.button(
                "Delete selected transaction",
                type="secondary",
                disabled=not confirm_delete
            ):

                try:
                    delete_expense(int(selected["Expense_ID"]))

                except Exception as e:
                    st.error(f"Could not delete transaction: {e}")

                else:
                    try:
                        export_powerbi_data()
                    except Exception as e:
                        st.warning(
                            f"Transaction deleted, but Power BI export failed: {e}"
                        )

                    st.success("Transaction deleted successfully.")
                    st.rerun()

        else:

            st.info(
                "No valid dated transactions are available to edit."
            )


# --------------------------------------------------
# ANALYTICS PAGE
# --------------------------------------------------

elif page == "Analytics":

    st.subheader("Spending Analytics")

    st.caption(
        "Explore patterns and understand your spending habits."
    )

    if expenses.empty:

        st.info(
            "Add transactions to unlock your analytics."
        )

    else:

        analytics_months = sorted(
            expenses["Date"]
            .dropna()
            .dt.strftime("%Y-%m")
            .unique(),
            reverse=True
        )

        selected_analytics_month = st.selectbox(
            "Analyse month",
            ["All months"] + list(analytics_months)
        )

        analytics_data = expenses.copy()

        if selected_analytics_month != "All months":

            analytics_data = analytics_data[
                analytics_data["Date"].dt.strftime("%Y-%m")
                == selected_analytics_month
            ]

        if analytics_data.empty:

            st.info(
                "No transactions found for this month."
            )

        else:

            # Net spending.
            total = float(
                analytics_data["Net_Amount"].sum()
            )

            # Average expense excludes refunds.
            expense_only = analytics_data[
                analytics_data["Transaction_Type"] == "Expense"
            ]

            average = (
                float(expense_only["Amount"].mean())
                if not expense_only.empty
                else 0.0
            )

            highest_transaction = (
                float(expense_only["Amount"].max())
                if not expense_only.empty
                else 0.0
            )

            a, b, c = st.columns(3)

            a.metric(
                "Net Spending",
                f"₹{total:,.2f}"
            )

            b.metric(
                "Average Expense",
                f"₹{average:,.2f}"
            )

            c.metric(
                "Largest Expense",
                f"₹{highest_transaction:,.2f}"
            )

            left, right = st.columns(2)

            # Category analytics.
            with left:

                by_category = (
                    analytics_data.groupby(
                        "Category",
                        as_index=False
                    )["Net_Amount"]
                    .sum()
                    .sort_values(
                        "Net_Amount",
                        ascending=False
                    )
                )

                bar_fig = px.bar(
                    by_category,
                    x="Category",
                    y="Net_Amount",
                    title="Net Spending by Category",
                    color_discrete_sequence=["#3B82F6"]
                )

                bar_fig.update_layout(
                    xaxis_title="Category",
                    yaxis_title="Net Spending (₹)"
                )

                st.plotly_chart(
                    style_plot(bar_fig),
                    use_container_width=True
                )

            # Daily analytics.
            with right:

                daily = analytics_data.dropna(
                    subset=["Date"]
                ).copy()

                daily["Day"] = daily["Date"].dt.strftime(
                    "%Y-%m-%d"
                )

                daily = (
                    daily.groupby(
                        "Day",
                        as_index=False
                    )["Net_Amount"]
                    .sum()
                    .sort_values("Day")
                )

                line_fig = px.line(
                    daily,
                    x="Day",
                    y="Net_Amount",
                    markers=True,
                    title="Daily Net Spending"
                )

                line_fig.update_traces(
                    line=dict(
                        color="#60A5FA",
                        width=3
                    )
                )

                line_fig.update_layout(
                    yaxis_title="Net Spending (₹)"
                )

                st.plotly_chart(
                    style_plot(line_fig),
                    use_container_width=True
                )

            # Monthly analytics.
            monthly = analytics_data.dropna(
                subset=["Date"]
            ).copy()

            monthly["Month"] = monthly["Date"].dt.strftime(
                "%Y-%m"
            )

            monthly = (
                monthly.groupby(
                    "Month",
                    as_index=False
                )["Net_Amount"]
                .sum()
                .sort_values("Month")
            )

            if len(monthly) > 1:

                monthly_fig = px.area(
                    monthly,
                    x="Month",
                    y="Net_Amount",
                    title="Monthly Net Spending Overview",
                    color_discrete_sequence=["#3B82F6"]
                )

                monthly_fig.update_layout(
                    yaxis_title="Net Spending (₹)"
                )

                st.plotly_chart(
                    style_plot(monthly_fig),
                    use_container_width=True
                )

            # Category breakdown.
            st.markdown("#### Category Breakdown")

            breakdown = by_category.copy()

            total_category_spending = (
                breakdown["Net_Amount"].sum()
            )

            if total_category_spending > 0:

                breakdown["Share"] = (
                    breakdown["Net_Amount"]
                    / total_category_spending
                    * 100
                ).round(1)

            else:

                breakdown["Share"] = 0.0

            st.dataframe(
                breakdown.rename(
                    columns={
                        "Category": "Category",
                        "Net_Amount": "Net Spent (₹)",
                        "Share": "Share (%)"
                    }
                ),
                use_container_width=True,
                hide_index=True
            )


# --------------------------------------------------
# MONTHLY BUDGET PAGE
# --------------------------------------------------

elif page == "Budget":

    st.subheader("Monthly Budget")

    st.caption(
        "Set a spending limit and track how much of it you use."
    )

    budgets = load_budgets()

    expense_months = []

    if not expenses.empty:

        expense_months = (
            expenses["Date"]
            .dropna()
            .dt.strftime("%Y-%m")
            .unique()
            .tolist()
        )

    current_month = date.today().strftime("%Y-%m")

    budget_months = sorted(
        set(
            expense_months
            + budgets["Month"].astype(str).tolist()
            + [current_month]
        ),
        reverse=True
    )

    selected_budget_month = st.selectbox(
        "Choose month",
        budget_months,
        key="selected_budget_month"
    )

    current_budget_row = budgets[
        budgets["Month"].astype(str)
        == selected_budget_month
    ]

    existing_budget = (
        float(current_budget_row.iloc[0]["Budget"])
        if not current_budget_row.empty
        else 8000.0
    )

    with st.form("monthly_budget_form"):

        monthly_budget = st.number_input(
            "Monthly budget (₹)",
            min_value=0.01,
            value=existing_budget,
            step=500.0,
            key=f"budget_amount_{selected_budget_month}"
        )

        save_budget_clicked = st.form_submit_button(
            "Save monthly budget",
            use_container_width=True
        )

    if save_budget_clicked:

        try:
            save_budget(
                selected_budget_month,
                monthly_budget
            )

        except Exception as e:
            st.error(f"Could not save budget: {e}")

        else:
            try:
                export_powerbi_data()
            except Exception as e:
                st.warning(
                    f"Budget saved, but Power BI export failed: {e}"
                )

            st.success(
                f"Budget saved for {selected_budget_month}."
            )

            st.rerun()

    # Reload after saving.
    budgets = load_budgets()

    current_budget_row = budgets[
        budgets["Month"].astype(str)
        == selected_budget_month
    ]

    if current_budget_row.empty:

        st.info(
            "Save a budget to see your monthly budget tracking."
        )

    else:

        saved_budget = float(
            current_budget_row.iloc[0]["Budget"]
        )

        if expenses.empty:

            monthly_spent = 0.0

        else:

            selected_month_expenses = expenses[
                expenses["Date"].dt.strftime("%Y-%m")
                == selected_budget_month
            ]

            monthly_spent = float(
                selected_month_expenses["Net_Amount"].sum()
            )

        remaining = saved_budget - monthly_spent

        percentage = (
            monthly_spent / saved_budget * 100
            if saved_budget > 0
            else 0.0
        )

        st.divider()

        st.markdown(
            f"#### Budget Overview · {selected_budget_month}"
        )

        budget_col1, budget_col2, budget_col3 = st.columns(3)

        budget_col1.metric(
            "Budget",
            f"₹{saved_budget:,.2f}"
        )

        budget_col2.metric(
            "Net Spent",
            f"₹{monthly_spent:,.2f}"
        )

        budget_col3.metric(
            "Remaining",
            f"₹{remaining:,.2f}",
            delta=f"₹{remaining:,.2f}"
        )

        st.markdown("#### Budget Usage")

        st.progress(
            min(max(percentage / 100, 0.0), 1.0)
        )

        st.write(
            f"You have used **{percentage:.1f}%** of your budget."
        )

        if percentage >= 100:

            st.error(
                "Budget exceeded. Your spending is above the monthly limit."
            )

        elif percentage >= 80:

            st.warning(
                "You have used more than 80% of your monthly budget."
            )

        else:

            st.success(
                "You are within your monthly budget."
            )