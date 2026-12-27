
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():

    all_data = pd.read_csv(DATA_DIR / "clean_delivered.csv")
    raw = pd.read_csv(DATA_DIR / "orders.csv")
    assignment = pd.read_csv(
        DATA_DIR / "experiment_assignment.csv"
    )

    all_data["created_ist"] = pd.to_datetime(
        all_data["created_ist"]
    )

    # Keep launch-period data for business analysis
    df = all_data[
        all_data["created_ist"] >= pd.Timestamp("2026-09-28")
    ].copy()

    df["hour"] = df["created_ist"].dt.hour

    df["period"] = df["hour"].apply(
        lambda x: "Night" if x < 4 else "Day"
    )

    df["on_time"] = (
        df["delivered_minutes"] <= df["promised_minutes"]
    )

    # Rider cost by hour
    rider_cost = {
        **{h: 58 for h in range(0, 4)},
        4: 42, 5: 42,
        **{h: 34 for h in range(6, 22)},
        22: 42, 23: 42
    }

    df["rider_cost"] = df["hour"].map(rider_cost)

    # Contribution before fixed night store cost
    df["order_contribution"] = (
        0.22 * (df["net_gmv"] - df["discount"])
        + df["delivery_fee"]
        - df["rider_cost"]
        - 7
    )

    return all_data, df, raw, assignment


all_data, df, raw, assignment = load_data()

# --------------------------------------------------
# CALCULATION FUNCTIONS
# --------------------------------------------------

def contribution_margin(data, store_cost):

    night_data = data[data["period"] == "Night"]

    if len(night_data) == 0:
        return 0

    return (
        night_data["order_contribution"].sum() - store_cost
    ) / len(night_data)


def refund_rate(data, period):

    selected = data[data["period"] == period]

    total_gmv = selected["gmv"].sum()
    refunded_gmv = -selected["refund_gmv"].fillna(0).sum()

    if total_gmv == 0:
        return 0

    return refunded_gmv / total_gmv * 100


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("🌙 Zippto Navigation")

page = st.sidebar.radio(
    "Select Dashboard",
    [
        "Executive Overview",
        "Night vs Day Analysis",
        "City Performance",
        "Free Delivery Experiment",
        "Data Quality"
    ]
)

cities = ["All Cities"] + sorted(df["city"].unique())

selected_city = st.sidebar.selectbox(
    "Select City",
    cities
)

if selected_city == "All Cities":
    view = df.copy()
    store_cost = 2300 * 4 * 4 * 56
else:
    view = df[df["city"] == selected_city].copy()
    store_cost = 2300 * 4 * 56

night = view[view["period"] == "Night"]
day = view[view["period"] == "Day"]

night_cm = contribution_margin(view, store_cost)
day_cm = (
    day["order_contribution"].mean()
    if len(day) else 0
)

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("🌙 ZIPTTO NIGHT OWL")
st.subheader("Midnight Grocery Delivery Analytics")

st.caption(
    "Business performance analysis | Launch period: "
    "28 September – 22 November 2026"
)

st.divider()

# --------------------------------------------------
# 1. EXECUTIVE OVERVIEW
# --------------------------------------------------

if page == "Executive Overview":

    st.header("Executive Overview")

    night_customers = (
        night.groupby("customer_id").size()
    )

    repeat_rate = (
        (night_customers >= 2).mean() * 100
        if len(night_customers) else 0
    )

    night_share = (
        len(night) / len(view) * 100
        if len(view) else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Clean Delivered Orders",
        f"{len(all_data):,}"
    )

    c2.metric(
        "Night Order Share",
        f"{night_share:.2f}%"
    )

    c3.metric(
        "Night Repeat Rate",
        f"{repeat_rate:.2f}%"
    )

    c4.metric(
        "Night CM / Order",
        f"₹{night_cm:.2f}"
    )

    c5, c6, c7, c8 = st.columns(4)

    c5.metric("Day CM / Order", f"₹{day_cm:.2f}")

    c6.metric(
        "Night Refund Rate",
        f"{refund_rate(view, 'Night'):.2f}%"
    )

    c7.metric(
        "Day Refund Rate",
        f"{refund_rate(view, 'Day'):.2f}%"
    )

    c8.metric("Cities", df["city"].nunique())

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        period_counts = (
            view["period"]
            .value_counts()
            .rename_axis("Period")
            .reset_index(name="Orders")
        )

        fig = px.pie(
            period_counts,
            names="Period",
            values="Orders",
            hole=0.45,
            title="Night vs Day Order Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:

        city_gmv = (
            view.groupby("city")["net_gmv"]
            .sum()
            .reset_index()
            .sort_values("net_gmv", ascending=False)
        )

        fig = px.bar(
            city_gmv,
            x="city",
            y="net_gmv",
            title="Net GMV by City",
            labels={"net_gmv": "Net GMV (₹)"}
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Business Insights")

    st.warning(
        f"Night operations generate a contribution margin of "
        f"₹{night_cm:.2f} per order."
    )

    st.info(
        "The night repeat rate indicates strong customer retention, "
        "but profitability requires improvement."
    )


# --------------------------------------------------
# 2. NIGHT VS DAY ANALYSIS
# --------------------------------------------------

elif page == "Night vs Day Analysis":

    st.header("Night vs Day Performance")

    comparison = view.groupby("period").agg(
        Orders=("order_id", "count"),
        AOV=("gmv", "mean"),
        On_Time=("on_time", "mean")
    ).reset_index()

    comparison["On_Time"] *= 100

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            comparison,
            x="period",
            y="AOV",
            color="period",
            title="Average Order Value"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:

        fig = px.bar(
            comparison,
            x="period",
            y="On_Time",
            color="period",
            title="On-Time Delivery (%)"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Hourly Order Trends")

    hourly = (
        view.groupby("hour")
        .size()
        .reset_index(name="Orders")
    )

    fig = px.line(
        hourly,
        x="hour",
        y="Orders",
        markers=True,
        title="Orders by Hour"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Contribution Margin")

    margin_data = pd.DataFrame({
        "Period": ["Night", "Day"],
        "CM per Order (₹)": [night_cm, day_cm]
    })

    fig = px.bar(
        margin_data,
        x="Period",
        y="CM per Order (₹)",
        color="Period",
        title="Contribution Margin Comparison"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Refund Rate")

    refunds = pd.DataFrame({
        "Period": ["Day", "Night"],
        "Refund Rate (%)": [
            refund_rate(view, "Day"),
            refund_rate(view, "Night")
        ]
    })

    fig = px.bar(
        refunds,
        x="Period",
        y="Refund Rate (%)",
        color="Period",
        title="Refunded GMV as Percentage of GMV"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(comparison.round(2), use_container_width=True)


# --------------------------------------------------
# 3. CITY PERFORMANCE
# --------------------------------------------------

elif page == "City Performance":

    st.header("City-wise Performance")

    city_data = view.groupby("city").agg(
        Orders=("order_id", "count"),
        Net_GMV=("net_gmv", "sum"),
        Average_GMV=("gmv", "mean"),
        On_Time_Rate=("on_time", "mean")
    ).reset_index()

    city_data["On_Time_Rate"] *= 100

    fig = px.bar(
        city_data,
        x="city",
        y="Net_GMV",
        color="Net_GMV",
        title="Net GMV by City"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Night Contribution Margin by City")

    city_margins = []

    for city in df["city"].unique():

        city_night = df[
            (df["city"] == city)
            & (df["period"] == "Night")
        ]

        margin = contribution_margin(
            city_night,
            2300 * 4 * 56
        )

        city_margins.append({
            "City": city,
            "Night CM per Order (₹)": margin
        })

    city_margin_df = pd.DataFrame(city_margins)

    fig = px.bar(
        city_margin_df,
        x="City",
        y="Night CM per Order (₹)",
        color="Night CM per Order (₹)",
        title="City-wise Night Profitability"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        city_margin_df.round(2),
        use_container_width=True
    )

    st.subheader("City Performance Table")

    st.dataframe(
        city_data.round(2),
        use_container_width=True
    )


# --------------------------------------------------
# 4. FREE DELIVERY EXPERIMENT
# --------------------------------------------------

elif page == "Free Delivery Experiment":

    st.header("Free Delivery Experiment")

    night_customer_orders = (
        df[df["period"] == "Night"]
        .groupby("customer_id")
        .size()
        .rename("night_orders")
    )

    experiment = assignment.merge(
        night_customer_orders,
        left_on="customer_id",
        right_index=True,
        how="left"
    )

    experiment["night_orders"] = (
        experiment["night_orders"].fillna(0)
    )

    results = experiment.groupby(
        "experiment_group"
    ).agg(
        Assigned_Users=("customer_id", "nunique"),
        Night_Orders=("night_orders", "sum"),
        Average_Orders=("night_orders", "mean")
    ).reset_index()

    control = results.loc[
        results["experiment_group"] == "control",
        "Average_Orders"
    ].iloc[0]

    free = results.loc[
        results["experiment_group"] == "free_delivery",
        "Average_Orders"
    ].iloc[0]

    lift = ((free / control) - 1) * 100

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Control Users",
        f"{int(results.loc[results.experiment_group == 'control', 'Assigned_Users'].iloc[0]):,}"
    )

    c2.metric(
        "Free Delivery Users",
        f"{int(results.loc[results.experiment_group == 'free_delivery', 'Assigned_Users'].iloc[0]):,}"
    )

    c3.metric("Order Lift", f"{lift:.2f}%")

    fig = px.bar(
        results,
        x="experiment_group",
        y="Average_Orders",
        color="experiment_group",
        title="Average Night Orders per Assigned User"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Experiment Results")

    st.dataframe(
        results.round(4),
        use_container_width=True
    )

    st.info(
        "Free delivery increased average night orders per assigned "
        "user by 14.85%. This does not establish an improvement in profit."
    )


# --------------------------------------------------
# 5. DATA QUALITY
# --------------------------------------------------

elif page == "Data Quality":

    st.header("Data Quality and Cleaning")

    duplicates = raw.duplicated(
        subset=["order_id"]
    ).sum()

    utc_count = (
        raw["created_at"]
        .astype(str)
        .str.endswith("Z")
        .sum()
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Raw Order Rows",
        f"{len(raw):,}"
    )

    c2.metric(
        "Duplicate Rows",
        f"{duplicates:,}"
    )

    c3.metric(
        "UTC Timestamp Rows",
        f"{utc_count:,}"
    )

    st.subheader("Order Status Distribution")

    status_data = (
        raw["status"]
        .value_counts()
        .reset_index()
    )

    status_data.columns = ["Status", "Count"]

    fig = px.bar(
        status_data,
        x="Status",
        y="Count",
        color="Status",
        title="Raw Order Status Distribution"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Data Summary")

    summary = pd.DataFrame({
        "Metric": [
            "Raw order rows",
            "Cleaned delivered orders",
            "Duplicate rows",
            "UTC timestamp rows"
        ],
        "Value": [
            len(raw),
            len(all_data),
            duplicates,
            utc_count
        ]
    })

    st.dataframe(summary, use_container_width=True)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "ZIPTTO NIGHT OWL | Business Analytics Case Study | "
    "Python • Pandas • Streamlit • Plotly"
)
