
import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Sales Performance Dashboard",
    page_icon="📊",
    layout="wide"
)

# ==========================================
# CUSTOM CSS STYLING
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #F4F7FB;
}

[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #DCE3ED;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0px 3px 8px rgba(0,0,0,0.05);
}

[data-testid="stMetricLabel"] {
    color: #475569;
    font-size: 15px;
}

[data-testid="stMetricValue"] {
    color: #1E3A8A;
    font-size: 28px;
    font-weight: bold;
}

h1 {
    color: #1E3A8A;
}

h2, h3 {
    color: #334155;
}

[data-testid="stSidebar"] {
    background-color: #E8EEF7;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# LOAD DATASET
# ==========================================

@st.cache_data
def load_data():
    data = pd.read_csv(
        "dataset/sales_data.csv",
        encoding="latin1"
    )

    data["Order Date"] = pd.to_datetime(
        data["Order Date"],
        format="mixed"
    )

    data["Ship Date"] = pd.to_datetime(
        data["Ship Date"],
        format="mixed"
    )

    return data


df = load_data()

# ==========================================
# DASHBOARD HEADER
# ==========================================

st.title("📊 Sales Performance Dashboard")

st.subheader("Business Sales & Profit Analysis")

st.markdown(
    "Explore sales performance, profitability, "
    "product categories and regional business trends."
)

st.divider()

# ==========================================
# SIDEBAR FILTERS
# ==========================================

st.sidebar.title("🔍 Dashboard Filters")

st.sidebar.markdown(
    "Customize your analysis using the filters below."
)

# Region Filter
regions = ["All"] + sorted(
    df["Region"].dropna().unique().tolist()
)

selected_region = st.sidebar.selectbox(
    "Select Region",
    regions
)

# Category Filter
categories = ["All"] + sorted(
    df["Category"].dropna().unique().tolist()
)

selected_category = st.sidebar.selectbox(
    "Select Category",
    categories
)

# Date Filter
min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Order Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# ==========================================
# APPLY FILTERS
# ==========================================

filtered_df = df.copy()

if selected_region != "All":
    filtered_df = filtered_df[
        filtered_df["Region"] == selected_region
    ]

if selected_category != "All":
    filtered_df = filtered_df[
        filtered_df["Category"] == selected_category
    ]

if len(selected_dates) == 2:

    start_date, end_date = selected_dates

    filtered_df = filtered_df[
        (filtered_df["Order Date"].dt.date >= start_date) &
        (filtered_df["Order Date"].dt.date <= end_date)
    ]

# ==========================================
# KPI CALCULATIONS
# ==========================================

total_sales = filtered_df["Sales"].sum()

total_profit = filtered_df["Profit"].sum()

total_orders = filtered_df["Order ID"].nunique()

profit_margin = (
    (total_profit / total_sales) * 100
    if total_sales != 0
    else 0
)

# ==========================================
# KPI CARDS
# ==========================================

st.write("## 📈 Business Performance KPIs")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "💰 Total Sales",
    f"${total_sales:,.2f}"
)

col2.metric(
    "📊 Total Profit",
    f"${total_profit:,.2f}"
)

col3.metric(
    "🛒 Total Orders",
    f"{total_orders:,}"
)

col4.metric(
    "📈 Profit Margin",
    f"{profit_margin:.2f}%"
)

st.divider()

# ==========================================
# MONTHLY SALES TREND
# ==========================================

st.write("## 📈 Monthly Sales Trend")

monthly_df = filtered_df.copy()

monthly_df["Month"] = (
    monthly_df["Order Date"]
    .dt.to_period("M")
    .astype(str)
)

monthly_sales = (
    monthly_df.groupby("Month")["Sales"]
    .sum()
    .reset_index()
)

fig_monthly = px.line(
    monthly_sales,
    x="Month",
    y="Sales",
    markers=True,
    title="Month-wise Revenue Analysis",
    labels={
        "Month": "Month",
        "Sales": "Total Sales ($)"
    }
)

fig_monthly.update_layout(
    template="plotly_white",
    hovermode="x unified"
)

st.plotly_chart(
    fig_monthly,
    use_container_width=True
)

# ==========================================
# REGION-WISE SALES COMPARISON
# ==========================================

st.write("## 🌎 Region-wise Sales Comparison")

region_sales = (
    filtered_df.groupby("Region")["Sales"]
    .sum()
    .reset_index()
    .sort_values("Sales", ascending=False)
)

fig_region = px.bar(
    region_sales,
    x="Region",
    y="Sales",
    color="Region",
    text_auto=".2s",
    title="Total Sales by Region",
    labels={
        "Region": "Sales Region",
        "Sales": "Total Revenue ($)"
    }
)

fig_region.update_layout(
    template="plotly_white",
    showlegend=False
)

st.plotly_chart(
    fig_region,
    use_container_width=True
)

# ==========================================
# CATEGORY-WISE REVENUE DONUT CHART
# ==========================================

st.write("## 🍩 Product-wise Revenue Distribution")

category_sales = (
    filtered_df.groupby("Category")["Sales"]
    .sum()
    .reset_index()
)

fig_category = px.pie(
    category_sales,
    names="Category",
    values="Sales",
    hole=0.5,
    title="Revenue Share by Product Category",
    color_discrete_sequence=px.colors.qualitative.Set2
)

fig_category.update_traces(
    textinfo="label+percent",
    hovertemplate=(
        "%{label}<br>"
        "Revenue: $%{value:,.2f}<br>"
        "Share: %{percent}<extra></extra>"
    )
)

st.plotly_chart(
    fig_category,
    use_container_width=True
)

# ==========================================
# SALES VS PROFIT COMPARISON
# ==========================================

st.write("## 💹 Sales vs Profit by Category")

category_performance = (
    filtered_df.groupby("Category")[["Sales", "Profit"]]
    .sum()
    .reset_index()
)

fig_performance = px.bar(
    category_performance,
    x="Category",
    y=["Sales", "Profit"],
    barmode="group",
    title="Category-wise Sales and Profit Comparison",
    labels={
        "Category": "Product Category",
        "value": "Amount ($)",
        "variable": "Metric"
    },
    color_discrete_map={
        "Sales": "#636EFA",
        "Profit": "#00CC96"
    }
)

fig_performance.update_layout(
    template="plotly_white",
    hovermode="x unified"
)

st.plotly_chart(
    fig_performance,
    use_container_width=True
)

st.divider()

# ==========================================
# DATASET OVERVIEW
# ==========================================

st.write("## 📋 Dataset Overview")

col1, col2 = st.columns(2)

col1.metric(
    "Total Records",
    f"{filtered_df.shape[0]:,}"
)

col2.metric(
    "Total Columns",
    f"{filtered_df.shape[1]}"
)



# ==========================================
# BUSINESS INSIGHTS
# ==========================================

st.write("## 💡 Business Insights")

if not filtered_df.empty:

    best_region = (
        filtered_df.groupby("Region")["Sales"]
        .sum()
        .idxmax()
    )

    best_category = (
        filtered_df.groupby("Category")["Sales"]
        .sum()
        .idxmax()
    )

    most_profitable_category = (
        filtered_df.groupby("Category")["Profit"]
        .sum()
        .idxmax()
    )

    st.success(
        f"🏆 Highest Revenue Region: {best_region}"
    )

    st.info(
        f"📦 Top Sales Category: {best_category}"
    )

    st.success(
        f"💰 Most Profitable Category: {most_profitable_category}"
    )

else:
    st.warning("No data available for selected filters.")



# ==========================================
# SALES DETAILS TABLE
# ==========================================

st.write("## 🗂️ Sales Details")

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)

# ==========================================
# DOWNLOAD FILTERED DATA
# ==========================================

csv_data = filtered_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="📥 Download Filtered Sales Data",
    data=csv_data,
    file_name="filtered_sales_data.csv",
    mime="text/csv"
)

# ==========================================
# FOOTER
# ==========================================

st.divider()
st.markdown("""
<div style="text-align:center;">
    <p style="margin:0;">Developed by <b>Chandani Devare</b></p>
    <p style="margin:0;">Sales Performance Dashboard</p>
    <p style="margin:0;">Data Analyst | Built with Python | Streamlit | Data Visualization | Plotly</p>
</div>
""", unsafe_allow_html=True)