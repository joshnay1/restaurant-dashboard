import streamlit as st
import pandas as pd
import plotly.express as px


# --------------------------------------------------
# page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Restaurant Performance Dashboard",
    layout="wide"
)


# --------------------------------------------------
# load data
# --------------------------------------------------

@st.cache_data
def load_data():

    df = pd.read_csv("data/Restaurant - restaurant_dataset.csv")

    # convert date
    df["Date"] = pd.to_datetime(df["Date"])

    return df


df = load_data()


# --------------------------------------------------
# title
# --------------------------------------------------

st.title("Restaurant Performance Dashboard")
st.markdown("### Restaurant Performance Analysis")


# --------------------------------------------------
# sidebar filters
# --------------------------------------------------

st.sidebar.header("Filters")

# date filter
min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# handle date selection
if len(date_range) == 2:

    start_date = pd.to_datetime(date_range[0])
    end_date = pd.to_datetime(date_range[1])

    filtered_df = df[
        (df["Date"] >= start_date) &
        (df["Date"] <= end_date)
    ]

else:
    filtered_df = df.copy()


# region filter
regions = st.sidebar.multiselect(
    "Region",
    options=sorted(df["Region"].unique()),
    default=sorted(df["Region"].unique())
)

filtered_df = filtered_df[
    filtered_df["Region"].isin(regions)
]


# category filter
categories = st.sidebar.multiselect(
    "Category",
    options=sorted(df["Category"].unique()),
    default=sorted(df["Category"].unique())
)

filtered_df = filtered_df[
    filtered_df["Category"].isin(categories)
]


# dish filter
dishes = st.sidebar.multiselect(
    "Dish",
    options=sorted(df["Dish"].unique()),
    default=sorted(df["Dish"].unique())
)

filtered_df = filtered_df[
    filtered_df["Dish"].isin(dishes)
]


# --------------------------------------------------
# calculate KPIs
# --------------------------------------------------

total_revenue = filtered_df["Total Revenue (USD)"].sum()

total_customers = filtered_df["Customers Served"].sum()

average_spend = (
    filtered_df["Total Revenue (USD)"].sum()
    / filtered_df["Customers Served"].sum()
    if filtered_df["Customers Served"].sum() > 0
    else 0
)

average_food_cost = filtered_df[
    "Food Cost Percentage (%)"
].mean()

high_satisfaction_percentage = (
    filtered_df["Satisfaction flag"].mean() * 100
    if len(filtered_df) > 0
    else 0
)


# best dish
if len(filtered_df) > 0:

    best_dish = (
        filtered_df.groupby("Dish")["Total Revenue (USD)"]
        .sum()
        .idxmax()
    )

else:
    best_dish = "N/A"


# top region
if len(filtered_df) > 0:

    top_region = (
        filtered_df.groupby("Region")["Total Revenue (USD)"]
        .sum()
        .idxmax()
    )

else:
    top_region = "N/A"


# --------------------------------------------------
# KPI cards
# --------------------------------------------------

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "Total Revenue",
        f"${total_revenue:,.0f}"
    )

with col2:

    st.metric(
        "Total Customers",
        f"{total_customers:,.0f}"
    )

with col3:

    st.metric(
        "Average Spend",
        f"${average_spend:,.2f}"
    )

with col4:

    st.metric(
        "Average Food Cost",
        f"{average_food_cost:.2f}%"
    )


col5, col6, col7, col8 = st.columns(4)

with col5:

    st.metric(
        "High Satisfaction",
        f"{high_satisfaction_percentage:.2f}%"
    )

with col6:

    st.metric(
        "Best Dish",
        best_dish
    )

with col7:

    st.metric(
        "Revenue / Customer",
        f"${average_spend:,.2f}"
    )

with col8:

    st.metric(
        "Top Performing Region",
        top_region
    )


st.divider()


# --------------------------------------------------
# row 1 - revenue analysis
# --------------------------------------------------

st.subheader("Revenue Analysis")

col1, col2 = st.columns(2)


# revenue by region
with col1:

    revenue_region = (
        filtered_df.groupby("Region")["Total Revenue (USD)"]
        .sum()
        .reset_index()
        .sort_values("Total Revenue (USD)", ascending=False)
    )

    fig_region = px.bar(
        revenue_region,
        x="Region",
        y="Total Revenue (USD)",
        title="Revenue by Region",
        text_auto=".2s"
    )

    fig_region.update_layout(
        xaxis_title="Region",
        yaxis_title="Revenue (USD)"
    )

    st.plotly_chart(
        fig_region,
        use_container_width=True
    )


# revenue by category
with col2:

    revenue_category = (
        filtered_df.groupby("Category")["Total Revenue (USD)"]
        .sum()
        .reset_index()
        .sort_values("Total Revenue (USD)", ascending=False)
    )

    fig_category = px.bar(
        revenue_category,
        x="Category",
        y="Total Revenue (USD)",
        title="Revenue by Category",
        text_auto=".2s"
    )

    fig_category.update_layout(
        xaxis_title="Category",
        yaxis_title="Revenue (USD)"
    )

    st.plotly_chart(
        fig_category,
        use_container_width=True
    )


# --------------------------------------------------
# row 2 - customers and satisfaction
# --------------------------------------------------

st.subheader("Customer Analysis")

col1, col2 = st.columns(2)


# customers served by dish
with col1:

    customers_dish = (
        filtered_df.groupby("Dish")["Customers Served"]
        .sum()
        .reset_index()
        .sort_values("Customers Served", ascending=False)
    )

    fig_customers = px.bar(
        customers_dish,
        x="Dish",
        y="Customers Served",
        title="Customers Served by Dish",
        text_auto=True
    )

    fig_customers.update_layout(
        xaxis_title="Dish",
        yaxis_title="Customers Served",
        xaxis_tickangle=-45
    )

    st.plotly_chart(
        fig_customers,
        use_container_width=True
    )


# satisfaction by category
with col2:

    satisfaction_category = (
        filtered_df.groupby("Category")["Customer Satisfaction"]
        .mean()
        .reset_index()
    )

    fig_satisfaction_category = px.bar(
        satisfaction_category,
        x="Category",
        y="Customer Satisfaction",
        title="Average Customer Satisfaction by Category",
        text_auto=".2f"
    )

    fig_satisfaction_category.update_layout(
        xaxis_title="Category",
        yaxis_title="Satisfaction Score",
        yaxis_range=[0, 5]
    )

    st.plotly_chart(
        fig_satisfaction_category,
        use_container_width=True
    )


# --------------------------------------------------
# row 3 - food cost and regional satisfaction
# --------------------------------------------------

st.subheader("Operational Analysis")

col1, col2 = st.columns(2)


# food cost by category
with col1:

    food_cost_category = (
        filtered_df.groupby("Category")[
            "Food Cost Percentage (%)"
        ]
        .mean()
        .reset_index()
    )

    fig_food_cost = px.bar(
        food_cost_category,
        x="Category",
        y="Food Cost Percentage (%)",
        title="Average Food Cost % by Category",
        text_auto=".2f"
    )

    fig_food_cost.update_layout(
        xaxis_title="Category",
        yaxis_title="Food Cost (%)"
    )

    st.plotly_chart(
        fig_food_cost,
        use_container_width=True
    )


# satisfaction by region
with col2:

    satisfaction_region = (
        filtered_df.groupby("Region")[
            "Customer Satisfaction"
        ]
        .mean()
        .reset_index()
    )

    fig_satisfaction_region = px.bar(
        satisfaction_region,
        x="Region",
        y="Customer Satisfaction",
        title="Average Customer Satisfaction by Region",
        text_auto=".2f"
    )

    fig_satisfaction_region.update_layout(
        xaxis_title="Region",
        yaxis_title="Satisfaction Score",
        yaxis_range=[0, 5]
    )

    st.plotly_chart(
        fig_satisfaction_region,
        use_container_width=True
    )


# --------------------------------------------------
# row 4 - top dishes
# --------------------------------------------------

st.subheader("Top Performing Dishes")

top_dishes = (
    filtered_df.groupby("Dish")["Total Revenue (USD)"]
    .sum()
    .reset_index()
    .sort_values(
        "Total Revenue (USD)",
        ascending=False
    )
    .head(5)
)

fig_top_dishes = px.bar(
    top_dishes,
    x="Dish",
    y="Total Revenue (USD)",
    title="Top 5 Dishes by Revenue",
    text_auto=".2s"
)

fig_top_dishes.update_layout(
    xaxis_title="Dish",
    yaxis_title="Revenue (USD)"
)

st.plotly_chart(
    fig_top_dishes,
    use_container_width=True
)


# --------------------------------------------------
# monthly revenue trend
# --------------------------------------------------

st.subheader("Monthly Revenue Trend")

monthly_revenue = (
    filtered_df
    .set_index("Date")
    .resample("ME")["Total Revenue (USD)"]
    .sum()
    .reset_index()
)

fig_monthly = px.line(
    monthly_revenue,
    x="Date",
    y="Total Revenue (USD)",
    title="Monthly Revenue Trend",
    markers=True
)

fig_monthly.update_layout(
    xaxis_title="Month",
    yaxis_title="Revenue (USD)"
)

st.plotly_chart(
    fig_monthly,
    use_container_width=True
)


# --------------------------------------------------
# key insights
# --------------------------------------------------

st.subheader(" Key Insights")

if len(filtered_df) > 0:

    top_revenue_region = (
        filtered_df.groupby("Region")["Total Revenue (USD)"]
        .sum()
        .idxmax()
    )

    top_revenue_dish = (
        filtered_df.groupby("Dish")["Total Revenue (USD)"]
        .sum()
        .idxmax()
    )

    top_customer_category = (
        filtered_df.groupby("Category")["Customers Served"]
        .sum()
        .idxmax()
    )

    highest_satisfaction_region = (
        filtered_df.groupby("Region")["Customer Satisfaction"]
        .mean()
        .idxmax()
    )

    highest_food_cost_category = (
        filtered_df.groupby("Category")[
            "Food Cost Percentage (%)"
        ]
        .mean()
        .idxmax()
    )

    st.markdown(
        f"""
        - **{top_revenue_region}** is the top revenue-generating region.
        - **{top_revenue_dish}** is the highest-revenue dish.
        - **{top_customer_category}** serves the highest number of customers.
        - **{highest_satisfaction_region}** has the highest average customer satisfaction.
        - **{highest_food_cost_category}** has the highest average food cost percentage.
        - Average revenue per customer is **${average_spend:,.2f}**.
        - Average food cost is **{average_food_cost:.2f}%**.
        """
    )

else:

    st.warning("No data available for the selected filters.")


# --------------------------------------------------
# data table
# --------------------------------------------------

with st.expander("View Filtered Dataset"):

    st.dataframe(
        filtered_df,
        use_container_width=True
    )