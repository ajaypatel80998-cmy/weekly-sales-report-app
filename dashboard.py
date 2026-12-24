
import streamlit as st
import pandas as pd
import plotly.express as px
import statistics

# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="Weekly Sales Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------------------------
# CUSTOM CSS
# ----------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #0E1117;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #161B22;
}

.main-title {
    font-size: 36px;
    font-weight: bold;
    color: #58A6FF;
}

.subtitle {
    color: #AAB4C3;
    font-size: 15px;
}

[data-testid="stMetric"] {
    background-color: #1C2533;
    border: 1px solid #303D50;
    padding: 20px;
    border-radius: 12px;
}

h2, h3 {
    color: #58A6FF !important;
}

</style>
""", unsafe_allow_html=True)

# ----------------------------------
# LOAD EXCEL DATA
# ----------------------------------

@st.cache_data
def load_data():
    df = pd.read_excel(
        "weekly_report.xlsx",
        engine="openpyxl",
        sheet_name="weekly_report"
    )
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Unable to load Excel file: {e}")
    st.stop()

# ----------------------------------
# SIDEBAR
# ----------------------------------

st.sidebar.title("📊 Sales Analytics")
st.sidebar.markdown("---")

st.sidebar.subheader("Navigation")

page = st.sidebar.radio(
    "Select Dashboard",
    [
        "🏠 Overview",
        "📋 Sales Report",
        "📈 Analytics"
    ]
)

st.sidebar.markdown("---")

st.sidebar.subheader("🔍 Product Filter")

products = ["All Products"] + sorted(
    df["Product"].dropna().unique().tolist()
)

selected_product = st.sidebar.selectbox(
    "Select Product",
    products
)

if selected_product != "All Products":
    filtered_df = df[
        df["Product"] == selected_product
    ]
else:
    filtered_df = df.copy()

st.sidebar.markdown("---")

st.sidebar.info(
    "Weekly Sales Dashboard\n\n"
    "Track revenue, expenses and product performance."
)

# ----------------------------------
# CALCULATIONS
# ----------------------------------

total_revenue = filtered_df["Revenue"].sum()
total_expense = filtered_df["Price"].sum()
total_profit = total_revenue - total_expense

total_products = filtered_df["Product"].nunique()

max_sale = filtered_df["Revenue"].max()
min_sale = filtered_df["Revenue"].min()
avg_sale = filtered_df["Revenue"].mean()

median_sale = statistics.median(
    filtered_df["Revenue"]
) if not filtered_df.empty else 0

mode_values = (
    statistics.multimode(filtered_df["Revenue"].tolist())
    if not filtered_df.empty else []
)

mode_sale = ", ".join(
    str(x) for x in mode_values
) if mode_values else "No mode"

# ----------------------------------
# DASHBOARD HEADER
# ----------------------------------

st.markdown(
    '<p class="main-title">📊 Weekly Sales Dashboard</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Monitor your weekly business performance '
    'and sales insights in one place.</p>',
    unsafe_allow_html=True
)

st.divider()

# ----------------------------------
# OVERVIEW PAGE
# ----------------------------------

if page == "🏠 Overview":

    st.subheader("📌 Business Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "💰 Total Revenue",
        f"₹{total_revenue:,.2f}"
    )

    col2.metric(
        "💸 Total Expense",
        f"₹{total_expense:,.2f}"
    )

    col3.metric(
        "📈 Total Profit",
        f"₹{total_profit:,.2f}"
    )

    col4.metric(
        "📦 Total Products",
        total_products
    )

    st.divider()

    # STATISTICS

    st.subheader("📊 Statistical Analysis")

    c1, c2, c3 = st.columns(3)

    c1.metric("Maximum Sale", f"₹{max_sale:,.2f}")
    c2.metric("Minimum Sale", f"₹{min_sale:,.2f}")
    c3.metric("Average Sale", f"₹{avg_sale:,.2f}")

    c4, c5, c6 = st.columns(3)

    c4.metric("Median Sale", f"₹{median_sale:,.2f}")
    c5.metric("Mode Sale", mode_sale)
    c6.metric("Profit Margin", 
        f"{(total_profit / total_revenue * 100):.2f}%"
        if total_revenue != 0 else "0%"
    )

    st.divider()

    # PIE CHART

    st.subheader("🍩 Product-wise Revenue Distribution")

    if not filtered_df.empty:

        fig = px.pie(
            filtered_df,
            names="Product",
            values="Revenue",
            hole=0.55,
            title="Weekly Revenue by Product",
            color_discrete_sequence=px.colors.qualitative.Set2
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0E1117",
            plot_bgcolor="#0E1117"
        )

        st.plotly_chart(fig, use_container_width=True)

# ----------------------------------
# SALES REPORT PAGE
# ----------------------------------

elif page == "📋 Sales Report":

    st.subheader("📋 Weekly Sales Report")

    st.write(
        "Complete overview of your weekly sales records."
    )

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("📥 Download Sales Report")

    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download CSV",
        data=csv,
        file_name="weekly_sales_report.csv",
        mime="text/csv"
    )

# ----------------------------------
# ANALYTICS PAGE
# ----------------------------------

elif page == "📈 Analytics":

    st.subheader("📈 Revenue vs Expense Analysis")

    if not filtered_df.empty:

        chart_data = filtered_df.melt(
            id_vars=["Product"],
            value_vars=["Revenue", "Price"],
            var_name="Category",
            value_name="Amount"
        )

        fig = px.bar(
            chart_data,
            x="Product",
            y="Amount",
            color="Category",
            barmode="group",
            title="Product-wise Revenue and Expense",
            color_discrete_sequence=["#58A6FF", "#FF6B6B"]
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0E1117",
            plot_bgcolor="#0E1117"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.divider()

        st.subheader("📊 Revenue Summary")

        summary = filtered_df.groupby(
            "Product"
        )[["Revenue", "Price"]].sum().reset_index()

        summary["Profit"] = (
            summary["Revenue"] - summary["Price"]
        )

        st.dataframe(
            summary,
            use_container_width=True,
            hide_index=True
        )

# ----------------------------------
# FOOTER
# ----------------------------------

st.divider()

st.caption(
    "© 2026 Weekly Sales Dashboard | "
    "Developed with Python, Streamlit, Pandas & Plotly 🚀"
)
