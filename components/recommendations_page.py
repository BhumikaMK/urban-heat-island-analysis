
import streamlit as st
import pandas as pd

from backend.geospatial import get_hotspots
from backend.recommendations import get_recommendations


def render_recommendations_page(df=None):

    st.title("🌳 Environmental Recommendations")

    st.caption(
        "Explore possible strategies for reducing "
        "urban heat across Bengaluru."
    )

    st.divider()

    # Check dataset availability
    if df is None or df.empty:
        st.warning(
            "Please upload and validate a temperature "
            "dataset from the Overview page."
        )
        return

    st.success(f"Dataset connected successfully: {len(df)} records.")

    # Introduction
    st.subheader("Reducing Urban Heat")

    st.write(
        """
        Urban Heat Island effects can be reduced through
        sustainable urban planning, increased vegetation,
        improved building materials and better land management.
        """
    )

    st.divider()

    # Recommendation categories
    st.subheader("Recommended Environmental Interventions")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🌳 Urban Greening")
        st.write(
            """
            - Increase tree plantation.
            - Develop urban parks.
            - Protect existing green spaces.
            - Introduce rooftop gardens.
            """
        )

    with col2:
        st.markdown("### 🏢 Sustainable Buildings")
        st.write(
            """
            - Use reflective roofing materials.
            - Introduce green roofs.
            - Improve building ventilation.
            - Encourage energy-efficient designs.
            """
        )

    st.divider()

    col3, col4 = st.columns(2)

    with col3:
        st.markdown("### 🛣️ Cool Infrastructure")
        st.write(
            """
            - Use cool pavement materials.
            - Increase shaded pedestrian pathways.
            - Reduce heat-absorbing surfaces.
            """
        )

    with col4:
        st.markdown("### 💧 Water Management")
        st.write(
            """
            - Develop urban water bodies.
            - Improve rainwater harvesting.
            - Preserve natural drainage systems.
            """
        )

    st.divider()

    # Dataset information
    st.subheader("Dataset Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Observations", len(df))

    with col2:
        st.metric("Unique Locations", df["location"].nunique())

    with col3:
        st.metric("Area Types", df["area_type"].nunique())

    st.divider()

    # --------------------------------
    # DATA-DRIVEN RECOMMENDATIONS
    # --------------------------------

    st.subheader("Data-driven Recommendations")

    analysis_df = df.copy()

    analysis_df["temperature_c"] = pd.to_numeric(
        analysis_df["temperature_c"],
        errors="coerce"
    )

    analysis_df["area_type"] = (
        analysis_df["area_type"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    analysis_df = analysis_df.dropna(
        subset=["temperature_c", "location"]
    )

    if analysis_df.empty:

        st.warning("Insufficient temperature data for analysis.")

    else:

        # 1. Urban Heat Priority Analysis

        location_analysis = (
            analysis_df.groupby(
                ["location", "area_type"]
            )["temperature_c"]
            .mean()
            .unstack()
        )

        st.markdown("### 1. Urban Heat Priority Analysis")

        if "built-up" in location_analysis.columns:

            built_data = location_analysis["built-up"].dropna()

            if not built_data.empty:

                hottest_location = built_data.idxmax()
                hottest_temperature = built_data.max()
                overall_built_average = built_data.mean()

                st.metric(
                    "Highest Built-up Temperature",
                    f"{hottest_temperature:.2f} °C",
                    f"{hottest_location}"
                )

                difference = hottest_temperature - overall_built_average

                if difference > 0:

                    st.warning(
                        f"{hottest_location} records the highest "
                        f"built-up average at {hottest_temperature:.2f} °C, "
                        f"which is {difference:.2f} °C above the average "
                        "across built-up locations."
                    )

                    st.write(
                        "**Recommended action:** Prioritise this location "
                        "for assessment of tree canopy coverage, shaded "
                        "streets and heat-absorbing surfaces."
                    )

        # 2. Built-up vs Green Comparison

        st.divider()

        st.markdown("### 2. Built-up vs Green Area Comparison")

        if (
            "built-up" in location_analysis.columns
            and "green" in location_analysis.columns
        ):

            comparison = location_analysis.dropna(
                subset=["built-up", "green"]
            ).copy()

            if not comparison.empty:

                comparison["temperature_gap"] = (
                    comparison["built-up"] - comparison["green"]
                )

                comparison = comparison.sort_values(
                    "temperature_gap",
                    ascending=False
                )

                st.dataframe(
                    comparison[
                        ["built-up", "green", "temperature_gap"]
                    ].rename(
                        columns={
                            "built-up": "Built-up Average (°C)",
                            "green": "Green Average (°C)",
                            "temperature_gap": "Temperature Gap (°C)"
                        }
                    ),
                    use_container_width=True
                )

                largest_gap = comparison["temperature_gap"].iloc[0]
                gap_location = comparison.index[0]

                if largest_gap > 0:

                    st.success(
                        f"{gap_location} has the largest positive "
                        f"built-up versus green temperature gap: "
                        f"{largest_gap:.2f} °C."
                    )

                    st.write(
                        "**Recommended action:** Investigate whether "
                        "additional green corridors, roadside trees "
                        "or pocket parks could improve local cooling."
                    )

                else:

                    st.info(
                        "The dataset does not show higher built-up "
                        "averages than green averages at the compared "
                        "locations."
                    )

        else:

            st.info(
                "Both built-up and green observations are required "
                "for location-level temperature comparisons."
            )

        # 3. Green Space Temperature Assessment

        st.divider()

        st.markdown("### 3. Green Space Temperature Assessment")

        if "green" in location_analysis.columns:

            green_data = location_analysis["green"].dropna()

            if not green_data.empty:

                hottest_green = green_data.idxmax()
                hottest_green_temp = green_data.max()
                green_average = green_data.mean()

                green_difference = hottest_green_temp - green_average

                st.metric(
                    "Highest Green Area Temperature",
                    f"{hottest_green_temp:.2f} °C",
                    hottest_green
                )

                if green_difference > 0:

                    st.warning(
                        f"{hottest_green} has the highest green-area "
                        f"average, {green_difference:.2f} °C above "
                        "the average across green locations."
                    )

                    st.write(
                        "**Recommended action:** Assess tree canopy "
                        "density, vegetation health, irrigation and "
                        "the availability of shaded areas at this location."
                    )

                else:

                    st.info(
                        "Green-area temperatures are similar across "
                        "the available locations."
                    )

        else:

            st.info("No green-area temperature records are available.")

        # 4. Overall Temperature Findings

        st.divider()

        st.markdown("### 4. Overall Temperature Findings")

        st.write(
            f"Analysis covered {analysis_df['location'].nunique()} "
            f"locations and {len(analysis_df)} valid temperature records."
        )

        st.write(
            f"The highest individual recorded temperature was "
            f"{analysis_df['temperature_c'].max():.2f} °C."
        )

        st.write(
            f"The lowest individual recorded temperature was "
            f"{analysis_df['temperature_c'].min():.2f} °C."
        )

    # --------------------------------
    # BACKEND-GENERATED RECOMMENDATIONS
    # --------------------------------

    st.divider()

    st.subheader("Backend-generated Recommendations")

    recommendations = get_recommendations(df)

    st.dataframe(
        recommendations.rename(
            columns={
                "location": "Location",
                "Difference": "Gap (°C)"
            }
        ).round(1),
        hide_index=True,
    )

    # --------------------------------
    # BUILT-UP HOTSPOTS
    # --------------------------------

    st.subheader("Built-up Hotspots")

    hotspots = get_hotspots(df)

    st.dataframe(
        hotspots[["location", "temperature_c"]].rename(
            columns={
                "location": "Location",
                "temperature_c": "Temperature (°C)"
            }
        ).round(1),
        hide_index=True,
    )
