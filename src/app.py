import streamlit as st
import pandas as pd
import plotly.express as px

# ----------------------------
# PAGE CONFIG
# ----------------------------
st.set_page_config(
    page_title="War Impact Dashboard",
    layout="wide"
)

# ----------------------------
# LOAD DATA
# ----------------------------
@st.cache_data
def load_data():
    return pd.read_csv("data/processed/features.csv")

df = load_data()

st.title("🌍 War Impact Analysis Dashboard")

st.markdown("""
### 📊 Exploring relationship between GDP, Conflict Events & Displacement
""")

# ----------------------------
# SIDEBAR FILTERS
# ----------------------------
st.sidebar.header("Filters")

countries = sorted(df["iso3"].unique())
selected_country = st.sidebar.selectbox("Select Country", countries)

year_range = st.sidebar.slider(
    "Select Year Range",
    int(df["year"].min()),
    int(df["year"].max()),
    (int(df["year"].min()), int(df["year"].max()))
)

# Apply filters
filtered_df = df[
    (df["iso3"] == selected_country) &
    (df["year"] >= year_range[0]) &
    (df["year"] <= year_range[1])
]

# ----------------------------
# HANDLE EMPTY DATA (IMPORTANT FIX)
# ----------------------------
if filtered_df.empty:
    st.warning("No data available for selected filters.")
    st.stop()

# ----------------------------
# GLOBAL OVERVIEW
# ----------------------------
st.subheader("🌍 Global Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Countries", df["iso3"].nunique())
col2.metric("Total Events", int(df["events"].sum()))
col3.metric("Total Displacement", int(df["total_displaced"].sum()))

st.divider()

# ----------------------------
# COUNTRY KPIs
# ----------------------------
st.subheader(f"📍 Country View: {selected_country}")

c1, c2, c3 = st.columns(3)

c1.metric("Events", int(filtered_df["events"].sum()))
c2.metric("Fatalities", int(filtered_df["fatalities"].sum()))
c3.metric("Displacement", int(filtered_df["total_displaced"].sum()))

st.divider()

# ----------------------------
# EVENTS TREND
# ----------------------------
st.subheader("📈 Conflict Events Over Time")

fig1 = px.line(
    filtered_df.sort_values("year"),
    x="year",
    y="events",
    markers=True,
    title="Conflict Events Trend"
)
st.plotly_chart(fig1, use_container_width=True)

# ----------------------------
# DISPLACEMENT TREND
# ----------------------------
st.subheader("🚨 Displacement Over Time")

fig2 = px.line(
    filtered_df.sort_values("year"),
    x="year",
    y="total_displaced",
    markers=True,
    title="Displacement Trend"
)
st.plotly_chart(fig2, use_container_width=True)

# ----------------------------
# GDP vs CONFLICT
# ----------------------------
st.subheader("💰 GDP vs Conflict")

fig3 = px.scatter(
    df,
    x="log_gdp",
    y="events",
    color="has_conflict",
    hover_data=["iso3", "year"],
    title="GDP vs Conflict Intensity"
)

st.plotly_chart(fig3, use_container_width=True)

# ----------------------------
# TOP 10 COUNTRIES
# ----------------------------
st.subheader("🔥 Top 10 Conflict Countries")

top10 = (
    df.groupby("iso3")["events"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

fig4 = px.bar(
    top10,
    x="iso3",
    y="events",
    labels={"iso3": "Country", "events": "Events"},
    title="Top 10 Countries by Conflict Events"
)

st.plotly_chart(fig4, use_container_width=True)

# ----------------------------
# INSIGHTS
# ----------------------------
st.success("""
💡 Key Insights:
- Conflict events are highly geographically concentrated
- Displacement spikes align with conflict escalation
- GDP does not guarantee lower conflict risk
- Majority of countries have zero conflict activity
""")