import streamlit as st
import pandas as pd
import pydeck as pdk


def render_heat_map_page(df=None):

    st.title("Bengaluru Heat Map")

    st.caption(
        "Explore geographical temperature distribution "
        "across Bengaluru."
    )

    st.divider()

    if df is None or df.empty:
        st.warning(
            "Please upload and validate a temperature "
            "dataset from the Overview page."
        )
        return

    # Prepare dataset
    map_df = df.copy()

    map_df["latitude"] = pd.to_numeric(
        map_df["latitude"], errors="coerce"
    )

    map_df["longitude"] = pd.to_numeric(
        map_df["longitude"], errors="coerce"
    )

    map_df["temperature_c"] = pd.to_numeric(
        map_df["temperature_c"], errors="coerce"
    )

    map_df["area_type"] = (
        map_df["area_type"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    map_df["location"] = map_df["location"].astype(str)

    map_df = map_df.dropna(
        subset=[
            "latitude",
            "longitude",
            "temperature_c",
            "location"
        ]
    )

    if map_df.empty:
        st.error("No valid geographical temperature records found.")
        return

    # Map filters
    st.subheader("Map Filters")

    col1, col2 = st.columns(2)

    with col1:
        selected_area = st.selectbox(
            "Select Area Type",
            ["All Areas", "Built-up", "Green"],
            key="heatmap_area"
        )

    with col2:
        locations = ["All Locations"] + sorted(
            map_df["location"].unique().tolist()
        )

        selected_location = st.selectbox(
            "Select Location",
            locations,
            key="heatmap_location"
        )

    # Apply filters
    filtered_df = map_df.copy()

    if selected_area != "All Areas":
        filtered_df = filtered_df[
            filtered_df["area_type"] == selected_area.lower()
        ]

    if selected_location != "All Locations":
        filtered_df = filtered_df[
            filtered_df["location"] == selected_location
        ]

    st.divider()

    st.subheader("Geographical Temperature Distribution")

    if filtered_df.empty:
        st.warning("No records match the selected filters.")
        return

    # Assign marker colours based on temperature
    def get_temperature_colour(temp):

        if temp < 25:
            return [49, 130, 189, 200]

        elif temp < 30:
            return [255, 193, 7, 200]

        elif temp < 35:
            return [255, 112, 67, 200]

        else:
            return [198, 40, 40, 200]

    filtered_df["colour"] = filtered_df[
        "temperature_c"
    ].apply(get_temperature_colour)

    # Create interactive map
    layer = pdk.Layer(
        "ScatterplotLayer",
        data=filtered_df,
        get_position="[longitude, latitude]",
        get_fill_color="colour",
        get_radius=180,
        stroked=True,
        # Ring colour shows the area type
        get_line_color="area_type === 'green' ? [20, 150, 90] : [30, 30, 30]",
        line_width_min_pixels=3,
        radius_min_pixels=6,
        radius_max_pixels=18,
        pickable=True,
        auto_highlight=True
    )

    view_state = pdk.ViewState(
        latitude=filtered_df["latitude"].mean(),
        longitude=filtered_df["longitude"].mean(),
        zoom=10,
        pitch=35
    )

    tooltip = {
        "html": """
        <b>Location:</b> {location}<br/>
        <b>Area Type:</b> {area_type}<br/>
        <b>Temperature:</b> {temperature_c} °C
        """,
        "style": {
            "backgroundColor": "white",
            "color": "black"
        }
    }

    deck = pdk.Deck(
        layers=[layer],
        initial_view_state=view_state,
        tooltip=tooltip,
        map_style=None
    )

    st.pydeck_chart(deck, use_container_width=True)

    # Map legend
    st.caption(
        "Temperature legend: "
        "Blue: Below 25°C | "
        "Yellow: 25–30°C | "
        "Orange: 30–35°C | "
        "Red: Above 35°C | "
        "Green ring: green site | Dark ring: built-up site"
    )

    st.divider()

    # Map information
    st.subheader("Map Information")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Records",
        len(filtered_df)
    )

    col2.metric(
        "Built-up Records",
        (filtered_df["area_type"] == "built-up").sum()
    )

    col3.metric(
        "Green Records",
        (filtered_df["area_type"] == "green").sum()
    )

    st.subheader("Temperature Details")

    st.dataframe(
        filtered_df[
            [
                "location",
                "area_type",
                "temperature_c",
                "latitude",
                "longitude"
            ]
        ],
        use_container_width=True
    )