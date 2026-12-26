
import streamlit as st
import pandas as pd


def render_visualization_page(df=None):

    st.title("📊 Temperature Visualizations")

    st.caption(
        "Explore temperature patterns and compare "
        "built-up and green areas across Bengaluru."
    )

    st.divider()

    # Check dataset availability
    if df is None or df.empty:

        st.warning(
            "Please upload and validate a temperature dataset "
            "from the Overview page to view visualizations."
        )
        return

    # Prepare dataset
   
    # Prepare dataset
    df = df.copy()

    df["temperature_c"] = pd.to_numeric(
        df["temperature_c"], errors="coerce"
    )

    df["date"] = pd.to_datetime(
        df["date"], errors="coerce"
    )

    # Check available dates
    st.write(
        "Number of unique dates:",
        df["date"].nunique()
    )

    st.write(
        "Available dates:",
        sorted(df["date"].dropna().astype(str).unique())
    )

    df["area_type"] = (
        df["area_type"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    df = df.dropna(
        subset=["temperature_c", "date", "location"]
    )


    # --------------------------------
    # ANALYSIS FILTERS
    # --------------------------------

    st.subheader("🔎 Analysis Filters")

    col1, col2 = st.columns(2)

    with col1:

        locations = ["All Locations"] + sorted(
            df["location"].unique().tolist()
        )

        selected_location = st.selectbox(
            "Select Location",
            locations
        )

    with col2:

        area_types = [
            "All Areas",
            "Built-up",
            "Green"
        ]

        selected_area = st.selectbox(
            "Select Area Type",
            area_types
        )

    filtered_df = df.copy()

    if selected_location != "All Locations":

        filtered_df = filtered_df[
            filtered_df["location"] == selected_location
        ]

    if selected_area != "All Areas":

        filtered_df = filtered_df[
            filtered_df["area_type"] == selected_area.lower()
        ]

    if filtered_df.empty:

        st.warning("No records match the selected filters.")
        return

    st.divider()

    # --------------------------------
    # TEMPERATURE COMPARISON
    # --------------------------------

    st.subheader("🌡️ Built-up vs Green Temperature")

    comparison = (
        filtered_df.groupby("area_type")["temperature_c"]
        .mean()
        .rename("Average Temperature (°C)")
    )

    st.bar_chart(comparison)

    # --------------------------------
    # TEMPERATURE TRENDS
    # --------------------------------

    st.divider()

    st.subheader("📈 Temperature Trends Over Time")

    trends = (
        filtered_df.groupby(
            ["date", "area_type"]
        )["temperature_c"]
        .mean()
        .unstack()
        .sort_index()
    )

    st.line_chart(trends)

    # --------------------------------
    # LOCATION-WISE ANALYSIS
    # --------------------------------

    st.divider()

    st.subheader("📍 Location-wise Temperature Analysis")

    location_analysis = (
        filtered_df.groupby("location")["temperature_c"]
        .mean()
        .sort_values(ascending=False)
    )

    st.bar_chart(location_analysis)

    # --------------------------------
    # SUMMARY
    # --------------------------------

    st.divider()

    st.subheader("📋 Temperature Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Temperature",
        f"{filtered_df['temperature_c'].mean():.2f} °C"
    )

    col2.metric(
        "Maximum Temperature",
        f"{filtered_df['temperature_c'].max():.2f} °C"
    )

    col3.metric(
        "Minimum Temperature",
        f"{filtered_df['temperature_c'].min():.2f} °C"
    )
