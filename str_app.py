
import streamlit as st
import pandas as pd
import psycopg2
import matplotlib.pyplot as plt
import os

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="URBAN PULSE",
    page_icon="🏙️",
    layout="wide"
)

# ==========================================
# DATABASE CONNECTION
# ==========================================

@st.cache_data
def load_data():
    conn = psycopg2.connect(
        host="localhost",
        database="urbanpulsenyc_db",
        user="postgres",
        password=os.getenv("DB_PASSWORD"),
        port="5432"
    )

    try:
        data = pd.read_sql_query(
            "SELECT * FROM service_requests_stage",
            conn
        )
    finally:
        conn.close()

    return data


df = load_data()

# ==========================================
# DATA PREPARATION
# ==========================================

df["created_date"] = pd.to_datetime(
    df["created_date"], errors="coerce"
)

df["resolution_hours"] = pd.to_numeric(
    df["resolution_hours"], errors="coerce"
)

df["is_closed"] = (
    df["is_closed"]
    .astype(str)
    .str.lower()
    .isin(["true", "1", "yes"])
    .astype(int)
)

# ==========================================
# TITLE
# ==========================================

st.title("🏙️ URBAN PULSE")

st.subheader(
    "Citizen Complaint Intelligence & Resolution Analytics"
)

st.markdown(
    "Analyze NYC 311 service requests, complaint trends, "
    "agency workload and resolution performance."
)

st.divider()

# ==========================================
# FILTERS
# ==========================================

st.subheader("Filter Service Requests")

col1, col2, col3 = st.columns(3)

with col1:
    boroughs = sorted(
        df["borough"].dropna().astype(str).unique()
    )

    selected_borough = st.selectbox(
        "Select Borough",
        ["All"] + boroughs
    )

with col2:
    complaints = sorted(
        df["complaint_type"].dropna().astype(str).unique()
    )

    selected_complaint = st.selectbox(
        "Select Complaint Type",
        ["All"] + complaints
    )

with col3:
    statuses = sorted(
        df["status"].dropna().astype(str).unique()
    )

    selected_status = st.selectbox(
        "Select Status",
        ["All"] + statuses
    )

# DATE FILTER

st.subheader("Select Date Range")

valid_dates = df["created_date"].dropna()

if valid_dates.empty:
    st.error("No valid created dates available.")
    st.stop()

min_date = valid_dates.min().date()
max_date = valid_dates.max().date()

date_range = st.date_input(
    "Choose Start Date and End Date",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# ==========================================
# APPLY FILTERS
# ==========================================

filtered_df = df.copy()

if len(date_range) == 2:
    start_date, end_date = date_range

    filtered_df = filtered_df[
        (filtered_df["created_date"].dt.date >= start_date)
        & (filtered_df["created_date"].dt.date <= end_date)
    ]

if selected_borough != "All":
    filtered_df = filtered_df[
        filtered_df["borough"].astype(str) == selected_borough
    ]

if selected_complaint != "All":
    filtered_df = filtered_df[
        filtered_df["complaint_type"].astype(str)
        == selected_complaint
    ]

if selected_status != "All":
    filtered_df = filtered_df[
        filtered_df["status"].astype(str) == selected_status
    ]

st.write("Total matching records:", len(filtered_df))

if filtered_df.empty:
    st.warning("No records found for the selected filters.")
    st.stop()

st.divider()

# ==========================================
# KPI CALCULATIONS
# ==========================================

total_requests = filtered_df["unique_key"].nunique()

closed_requests = (
    filtered_df["is_closed"] == 1
).sum()

open_requests = (
    filtered_df["is_closed"] == 0
).sum()

valid_resolution = filtered_df["resolution_hours"].dropna()

valid_resolution = valid_resolution[
    valid_resolution >= 0
]

median_resolution = (
    valid_resolution.median()
    if not valid_resolution.empty else 0
)

over_72 = (
    (valid_resolution > 72).sum()
    / len(valid_resolution) * 100
    if not valid_resolution.empty else 0
)

# ==========================================
# KPI CARDS
# ==========================================

st.subheader("Key Performance Indicators")

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total Requests", f"{total_requests:,}")
c2.metric("Closed Requests", f"{closed_requests:,}")
c3.metric("Open Requests", f"{open_requests:,}")
c4.metric("Median Resolution", f"{median_resolution:.2f} hrs")
c5.metric("Over 72 Hours", f"{over_72:.2f}%")

st.divider()

# ==========================================
# DASHBOARD INTRODUCTION
# ==========================================

st.header("📊 NYC 311 Analytics Dashboard")

st.markdown("""
Explore complaint patterns, agency performance,
borough-wise demand and service resolution trends.
""")

# ==========================================
# KEY FINDINGS AND INSIGHTS
# ==========================================

st.divider()

st.header("🔍 Key Findings & Insights")

top_complaint = filtered_df["complaint_type"].value_counts()
top_borough = filtered_df["borough"].value_counts()
top_agency = filtered_df["agency_name"].value_counts()

col1, col2, col3 = st.columns(3)

with col1:
    if not top_complaint.empty:
        st.metric(
            "Most Reported Complaint",
            top_complaint.index[0],
            f"{top_complaint.iloc[0]:,} requests"
        )

with col2:
    if not top_borough.empty:
        st.metric(
            "Highest Complaint Borough",
            top_borough.index[0],
            f"{top_borough.iloc[0]:,} requests"
        )

with col3:
    if not top_agency.empty:
        st.metric(
            "Highest Workload Agency",
            top_agency.index[0],
            f"{top_agency.iloc[0]:,} requests"
        )

st.write(
    f"Median valid resolution time: "
    f"{median_resolution:.2f} hours."
)

st.write(
    f"Requests taking more than 72 hours: "
    f"{over_72:.2f}% of valid resolution records."
)

# ==========================================
# DATA PREVIEW
# ==========================================

st.divider()

st.subheader("Service Request Data Preview")

st.dataframe(
    filtered_df.head(100),
    use_container_width=True
)

st.caption(
    f"Showing up to 100 records from "
    f"{len(filtered_df):,} matching records."
)

# ==========================================
# DASHBOARD VISUALIZATIONS
# ==========================================

st.divider()

st.header("📈 Dashboard Visualizations")

visualization = st.selectbox(
    "Select Visualization",
    [
        "1. Top 10 Complaint Categories",
        "2. Agency Workload Distribution",
        "3. Request Volume by Borough",
        "4. Monthly Request Trend",
        "5. Requests by Weekday and Hour",
        "6. Request Status Distribution",
        "7. Resolution Time Statistics",
        "8. Median Resolution by Complaint",
        "9. Median Resolution by Agency",
        "10. Resolution Time Outliers",
        "11. Resolution Time Distribution",
        "12. Geographic Complaint Concentration",
        "13. Closure Rate by Borough",
        "14. High Volume and Long Resolution Categories",
        "15. Complaint Volume vs Resolution Time"
    ],
    key="dashboard_visualization"
)

st.subheader(visualization)

# ==========================================
# 1. TOP 10 COMPLAINT CATEGORIES
# ==========================================

if visualization == "1. Top 10 Complaint Categories":

    data = filtered_df["complaint_type"].value_counts().head(10)

    st.bar_chart(data)

# ==========================================
# 2. AGENCY WORKLOAD
# ==========================================

elif visualization == "2. Agency Workload Distribution":

    data = filtered_df["agency_name"].value_counts().head(10)

    st.bar_chart(data)

# ==========================================
# 3. REQUEST VOLUME BY BOROUGH
# ==========================================

elif visualization == "3. Request Volume by Borough":

    data = filtered_df["borough"].value_counts()

    st.bar_chart(data)

# ==========================================
# 4. MONTHLY REQUEST TREND
# ==========================================

elif visualization == "4. Monthly Request Trend":

    monthly = (
        filtered_df
        .dropna(subset=["created_date"])
        .set_index("created_date")
        .resample("ME")
        .size()
    )

    st.line_chart(monthly)

# ==========================================
# 5. WEEKDAY AND HOUR
# ==========================================

elif visualization == "5. Requests by Weekday and Hour":

    weekday_hour = filtered_df.pivot_table(
        index="created_weekday",
        columns="created_hour",
        values="unique_key",
        aggfunc="count",
        fill_value=0
    )

    st.dataframe(
        weekday_hour,
        use_container_width=True
    )

    if not weekday_hour.empty:
        fig, ax = plt.subplots(figsize=(12, 5))

        ax.imshow(weekday_hour, aspect="auto")

        ax.set_xticks(range(len(weekday_hour.columns)))
        ax.set_xticklabels(weekday_hour.columns)

        ax.set_yticks(range(len(weekday_hour.index)))
        ax.set_yticklabels(weekday_hour.index)

        ax.set_xlabel("Hour")
        ax.set_ylabel("Weekday")
        ax.set_title("Requests by Weekday and Hour")

        st.pyplot(fig)
        plt.close(fig)

# ==========================================
# 6. STATUS DISTRIBUTION
# ==========================================

elif visualization == "6. Request Status Distribution":

    data = filtered_df["status"].value_counts()

    st.bar_chart(data)

# ==========================================
# 7. RESOLUTION STATISTICS
# ==========================================

elif visualization == "7. Resolution Time Statistics":

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Resolution Hours",
        f"{valid_resolution.mean():.2f}"
        if not valid_resolution.empty else "N/A"
    )

    col2.metric(
        "Median Resolution Hours",
        f"{median_resolution:.2f}"
    )

    col3.metric(
        "Maximum Resolution Hours",
        f"{valid_resolution.max():.2f}"
        if not valid_resolution.empty else "N/A"
    )

    st.write(valid_resolution.describe())

# ==========================================
# 8. MEDIAN RESOLUTION BY COMPLAINT
# ==========================================

elif visualization == "8. Median Resolution by Complaint":

    data = (
        filtered_df.groupby("complaint_type")["resolution_hours"]
        .median()
        .dropna()
        .nlargest(10)
    )

    st.bar_chart(data)

# ==========================================
# 9. MEDIAN RESOLUTION BY AGENCY
# ==========================================

elif visualization == "9. Median Resolution by Agency":

    data = (
        filtered_df.groupby("agency_name")["resolution_hours"]
        .median()
        .dropna()
        .nlargest(10)
    )

    st.bar_chart(data)

# ==========================================
# 10. RESOLUTION TIME OUTLIERS
# ==========================================

elif visualization == "10. Resolution Time Outliers":

    if not valid_resolution.empty:

        fig, ax = plt.subplots()

        ax.boxplot(valid_resolution)

        ax.set_ylabel("Resolution Hours")
        ax.set_title("Resolution Time Outlier Analysis")

        st.pyplot(fig)
        plt.close(fig)

    else:
        st.info("No resolution data available.")

# ==========================================
# 11. RESOLUTION TIME DISTRIBUTION
# ==========================================

elif visualization == "11. Resolution Time Distribution":

    if not valid_resolution.empty:

        fig, ax = plt.subplots()

        ax.hist(valid_resolution, bins=30)

        ax.set_xlabel("Resolution Hours")
        ax.set_ylabel("Frequency")
        ax.set_title("Resolution Time Distribution")

        st.pyplot(fig)
        plt.close(fig)

    else:
        st.info("No resolution data available.")

# ==========================================
# 12. GEOGRAPHIC CONCENTRATION
# ==========================================

elif visualization == "12. Geographic Complaint Concentration":

    geo = filtered_df.dropna(
        subset=["latitude", "longitude"]
    ).copy()

    geo["latitude"] = pd.to_numeric(
        geo["latitude"], errors="coerce"
    )

    geo["longitude"] = pd.to_numeric(
        geo["longitude"], errors="coerce"
    )

    geo = geo.dropna(
        subset=["latitude", "longitude"]
    )

    if not geo.empty:

        st.map(
            geo[["latitude", "longitude"]].rename(
                columns={
                    "latitude": "lat",
                    "longitude": "lon"
                }
            )
        )

    else:
        st.info("No valid geographic coordinates.")

# ==========================================
# 13. CLOSURE RATE BY BOROUGH
# ==========================================

elif visualization == "13. Closure Rate by Borough":

    closure = filtered_df.groupby("borough").agg(
        total=("unique_key", "count"),
        closed=("is_closed", "sum")
    )

    closure["closure_rate"] = (
        closure["closed"] / closure["total"] * 100
    )

    st.bar_chart(closure["closure_rate"])

# ==========================================
# 14. HIGH VOLUME AND LONG RESOLUTION
# ==========================================

elif visualization == "14. High Volume and Long Resolution Categories":

    high_volume = filtered_df.groupby("complaint_type").agg(
        total_requests=("unique_key", "count"),
        median_hours=("resolution_hours", "median")
    ).dropna()

    st.dataframe(
        high_volume.sort_values(
            ["total_requests", "median_hours"],
            ascending=False
        ).head(20),
        use_container_width=True
    )

# ==========================================
# 15. VOLUME VS RESOLUTION TIME
# ==========================================

elif visualization == "15. Complaint Volume vs Resolution Time":

    high_volume = filtered_df.groupby("complaint_type").agg(
        total_requests=("unique_key", "count"),
        median_hours=("resolution_hours", "median")
    ).dropna()

    if not high_volume.empty:

        fig, ax = plt.subplots(figsize=(10, 5))

        ax.scatter(
            high_volume["total_requests"],
            high_volume["median_hours"]
        )

        ax.set_xlabel("Total Requests")
        ax.set_ylabel("Median Resolution Hours")

        ax.set_title(
            "Complaint Volume vs Resolution Time"
        )

        st.pyplot(fig)
        plt.close(fig)

    else:
        st.info("No data available for this visualization.")

# ==========================================
# END OF DASHBOARD
# ==========================================

st.divider()

st.caption(
    "URBAN PULSE | NYC 311 Citizen Complaint Analytics"
)
