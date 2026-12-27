from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ==================================================
# CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)


# ==================================================
# LOAD DATA
# ==================================================

@st.cache_data
def load_data():

    all_data = pd.read_csv(DATA_DIR / "clean_delivered.csv")
    raw = pd.read_csv(DATA_DIR / "orders.csv")
    assignment = pd.read_csv(DATA_DIR / "experiment_assignment.csv")

    all_data["created_ist"] = pd.to_datetime(
        all_data["created_ist"]
    )

    # Launch period begins on 28 September 2026
    launch_date = pd.Timestamp("2026-09-28")

    df = all_data[
        all_data["created_ist"] >= launch_date
    ].copy()

    df["hour"] = df["created_ist"].dt.hour
    df["date"] = df["created_ist"].dt.date

    df["period"] = df["hour"].apply(
        lambda h: "Night" if h < 4 else "Day"
    )

    df["on_time"] = (
        df["delivered_minutes"] <= df["promised_minutes"]
    )

    # Hour bands
    def get_hour_band(hour):
        if 0 <= hour <= 3:
            return "Midnight (00–03)"
        elif 4 <= hour <= 7:
            return "Early Morning (04–07)"
        elif 8 <= hour <= 11:
            return "Morning (08–11)"
        elif 12 <= hour <= 15:
            return "Afternoon (12–15)"
        elif 16 <= hour <= 19:
            return "Evening (16–19)"
        else:
            return "Late Evening (20–23)"

    df["hour_band"] = df["hour"].apply(get_hour_band)

    # Week number from launch
    df["week_number"] = (
        (df["created_ist"] - launch_date).dt.days // 7
    ) + 1

    df["week"] = "Week " + df["week_number"].astype(str)

    # Rider cost by hour
    rider_cost = {
        **{h: 58 for h in range(0, 4)},
        4: 42,
        5: 42,
        **{h: 34 for h in range(6, 22)},
        22: 42,
        23: 42
    }

    df["rider_cost"] = df["hour"].map(rider_cost)

    # Contribution before fixed night store cost
    df["order_contribution"] = (
        0.22 * (df["net_gmv"] - df["discount"])
        + df["delivery_fee"]
        - df["rider_cost"]
        - 7
    )

    # Attach experiment assignment to each order
    if (
        "customer_id" in assignment.columns
        and "experiment_group" in assignment.columns
    ):
        df = df.merge(
            assignment[["customer_id", "experiment_group"]],
            on="customer_id",
            how="left"
        )
    else:
        df["experiment_group"] = "Unknown"

    return all_data, df, raw, assignment


all_data, df, raw, assignment = load_data()


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def money(value):
    return f"₹{value:,.2f}"


def safe_mean(series):
    return series.mean() if len(series) else 0


def refund_rate(data, period):

    selected = data[data["period"] == period]

    total_gmv = selected["gmv"].sum()
    refunded_gmv = -selected["refund_gmv"].fillna(0).sum()

    if total_gmv == 0:
        return 0

    return refunded_gmv / total_gmv * 100


def calculate_night_cm(data):

    night_data = data[data["period"] == "Night"].copy()

    if night_data.empty:
        return 0

    # Fixed store cost:
    # ₹2,300 per store per night, 4 stores per city.
    # Count calendar nights represented in the selected data.
    number_of_nights = night_data["date"].nunique()
    number_of_cities = night_data["city"].nunique()

    fixed_store_cost = (
        2300 * 4 * number_of_cities * number_of_nights
    )

    return (
        night_data["order_contribution"].sum() - fixed_store_cost
    ) / len(night_data)


def calculate_day_cm(data):

    day_data = data[data["period"] == "Day"]

    return safe_mean(day_data["order_contribution"])


def show_order_drilldown(data):

    st.subheader("Order-Level Drill-down")

    columns = [
        "order_id",
        "customer_id",
        "city",
        "created_ist",
        "hour",
        "period",
        "gmv",
        "net_gmv",
        "delivery_fee",
        "order_contribution",
        "on_time",
        "experiment_group"
    ]

    available_columns = [
        col for col in columns if col in data.columns
    ]

    st.dataframe(
        data[available_columns].sort_values(
            "created_ist",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

    csv = data[available_columns].to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download filtered orders",
        data=csv,
        file_name="zippto_filtered_orders.csv",
        mime="text/csv"
    )


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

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

st.sidebar.divider()
st.sidebar.subheader("Interactive Filters")


# City filter
cities = ["All Cities"] + sorted(df["city"].dropna().unique().tolist())

selected_city = st.sidebar.selectbox(
    "City",
    cities
)


# Hour band filter
hour_bands = [
    "All Hours",
    "Midnight (00–03)",
    "Early Morning (04–07)",
    "Morning (08–11)",
    "Afternoon (12–15)",
    "Evening (16–19)",
    "Late Evening (20–23)"
]

selected_hour_band = st.sidebar.selectbox(
    "Hour Band",
    hour_bands
)


# Week filter
weeks = sorted(
    df["week_number"].dropna().unique().tolist()
)

week_options = ["All Weeks"] + [
    f"Week {int(w)}" for w in weeks
]

selected_week = st.sidebar.selectbox(
    "Week",
    week_options
)


# Experiment group filter
groups = ["All Groups"] + sorted(
    df["experiment_group"].dropna().unique().tolist()
)

selected_group = st.sidebar.selectbox(
    "Experiment Group",
    groups
)


# ==================================================
# APPLY FILTERS
# ==================================================

view = df.copy()

if selected_city != "All Cities":
    view = view[view["city"] == selected_city]

if selected_hour_band != "All Hours":
    view = view[view["hour_band"] == selected_hour_band]

if selected_week != "All Weeks":
    week_num = int(selected_week.replace("Week ", ""))
    view = view[view["week_number"] == week_num]

if selected_group != "All Groups":
    view = view[
        view["experiment_group"] == selected_group
    ]


night = view[view["period"] == "Night"]
day = view[view["period"] == "Day"]

night_cm = calculate_night_cm(view)
day_cm = calculate_day_cm(view)

st.sidebar.divider()

st.sidebar.caption(
    f"Filtered orders: {len(view):,}"
)


# ==================================================
# HEADER
# ==================================================

st.title("🌙 ZIPTTO NIGHT OWL")
st.subheader("Midnight Grocery Delivery Analytics")

st.caption(
    "Business performance analysis | "
    "Launch period: 28 September – 22 November 2026"
)

st.caption(
    "Use the sidebar filters to explore performance by city, "
    "hour band, week and experiment group."
)

st.divider()


# ==================================================
# 1. EXECUTIVE OVERVIEW
# ==================================================

if page == "Executive Overview":

    st.header("Executive Overview")

    night_customers = night.groupby("customer_id").size()

    repeat_rate = (
        (night_customers >= 2).mean() * 100
        if len(night_customers) else 0
    )

    night_share = (
        len(night) / len(view) * 100
        if len(view) else 0
    )

    aov = safe_mean(view["gmv"])

    on_time_rate = (
        safe_mean(view["on_time"]) * 100
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Filtered Orders", f"{len(view):,}")
    c2.metric("Night Order Share", f"{night_share:.2f}%")
    c3.metric("Night Repeat Rate", f"{repeat_rate:.2f}%")
    c4.metric("Average Order Value", money(aov))

    c5, c6, c7, c8 = st.columns(4)

    c5.metric("Night CM / Order", money(night_cm))
    c6.metric("Day CM / Order", money(day_cm))
    c7.metric("On-Time Delivery", f"{on_time_rate:.2f}%")
    c8.metric("Cities", view["city"].nunique())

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

    st.write(
        f"Total filtered net GMV: **{money(view['net_gmv'].sum())}**"
    )

    st.write(
        f"Night orders: **{len(night):,}** | "
        f"Day orders: **{len(day):,}**"
    )

    if night_cm < 0:
        st.warning(
            f"Night operations have a negative contribution margin "
            f"of {money(night_cm)} per order under the current cost model."
        )
    else:
        st.success(
            f"Night operations have a positive contribution margin "
            f"of {money(night_cm)} per order."
        )

    show_order_drilldown(view)


# ==================================================
# 2. NIGHT VS DAY ANALYSIS
# ==================================================

elif page == "Night vs Day Analysis":

    st.header("Night vs Day Performance")

    comparison = view.groupby("period").agg(
        Orders=("order_id", "count"),
        GMV=("gmv", "sum"),
        Net_GMV=("net_gmv", "sum"),
        AOV=("gmv", "mean"),
        On_Time=("on_time", "mean")
    ).reset_index()

    comparison["On_Time"] *= 100

    comparison["CM_per_Order"] = comparison["period"].apply(
        lambda p: night_cm if p == "Night" else day_cm
    )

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

    st.subheader("Performance Table")

    st.dataframe(
        comparison.round(2),
        use_container_width=True,
        hide_index=True
    )

    show_order_drilldown(view)


# ==================================================
# 3. CITY PERFORMANCE
# ==================================================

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

    for city in view["city"].dropna().unique():

        city_data_filtered = view[
            view["city"] == city
        ]

        margin = calculate_night_cm(city_data_filtered)

        city_margins.append({
            "City": city,
            "Night CM per Order (₹)": margin
        })

    city_margin_df = pd.DataFrame(city_margins)

    if not city_margin_df.empty:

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
            use_container_width=True,
            hide_index=True
        )

    st.subheader("City Performance Table")

    st.dataframe(
        city_data.round(2),
        use_container_width=True,
        hide_index=True
    )

    show_order_drilldown(view)


# ==================================================
# 4. FREE DELIVERY EXPERIMENT
# ==================================================

elif page == "Free Delivery Experiment":

    st.header("Free Delivery Experiment")

    # Experiment results use the complete assigned-user population.
    # City, hour-band and week filters are applied to the order data.
    experiment_data = assignment.copy()

    night_customer_orders = (
        view[view["period"] == "Night"]
        .groupby("customer_id")
        .size()
        .rename("night_orders")
    )

    experiment_data = experiment_data.merge(
        night_customer_orders,
        on="customer_id",
        how="left"
    )

    experiment_data["night_orders"] = (
        experiment_data["night_orders"].fillna(0)
    )

    if selected_group != "All Groups":
        experiment_data = experiment_data[
            experiment_data["experiment_group"] == selected_group
        ]

    results = experiment_data.groupby(
        "experiment_group"
    ).agg(
        Assigned_Users=("customer_id", "nunique"),
        Night_Orders=("night_orders", "sum"),
        Average_Orders=("night_orders", "mean")
    ).reset_index()

    if len(results) > 0:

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
            use_container_width=True,
            hide_index=True
        )

        if selected_group == "All Groups":

            control_rows = results[
                results["experiment_group"] == "control"
            ]

            free_rows = results[
                results["experiment_group"] == "free_delivery"
            ]

            if not control_rows.empty and not free_rows.empty:

                control = control_rows["Average_Orders"].iloc[0]
                free = free_rows["Average_Orders"].iloc[0]

                lift = (
                    ((free / control) - 1) * 100
                    if control else 0
                )

                c1, c2, c3 = st.columns(3)

                c1.metric(
                    "Control Users",
                    f"{int(control_rows['Assigned_Users'].iloc[0]):,}"
                )

                c2.metric(
                    "Free Delivery Users",
                    f"{int(free_rows['Assigned_Users'].iloc[0]):,}"
                )

                c3.metric("Order Lift", f"{lift:.2f}%")

                st.info(
                    "The observed order-frequency difference does not "
                    "by itself establish an improvement in profitability."
                )

    else:
        st.info("No experiment data is available for these filters.")


# ==================================================
# 5. DATA QUALITY
# ==================================================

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

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Raw Order Rows", f"{len(raw):,}")
    c2.metric("Clean Delivered Orders", f"{len(all_data):,}")
    c3.metric("Duplicate Rows", f"{duplicates:,}")
    c4.metric("UTC Timestamp Rows", f"{utc_count:,}")

    st.divider()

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
            "UTC timestamp rows",
            "Cities in launch period",
            "Experiment assigned users"
        ],
        "Value": [
            len(raw),
            len(all_data),
            duplicates,
            utc_count,
            df["city"].nunique(),
            assignment["customer_id"].nunique()
        ]
    })

    st.dataframe(
        summary,
        use_container_width=True,
        hide_index=True
    )


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "ZIPTTO NIGHT OWL | Business Analytics Case Study | "
    "Python • Pandas • Streamlit • Plotly"
)