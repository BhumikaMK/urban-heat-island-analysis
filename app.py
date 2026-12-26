from io import BytesIO
from pathlib import Path

import streamlit as st

from components.theme import apply_theme
from components.insights import render_overview_stats, render_method_note

from components.dataset_info import render_dataset_info
from components.data_upload import render_data_upload
from components.dataset_summary import render_dataset_summary
from components.hero3d import render_hero
from utils.validation import validate_csv
from components.about_page import render_about_page
from components.recommendations_page import render_recommendations_page
from components.heat_map_page import render_heat_map_page
from components.visualization_page import render_visualization_page
from components.metric_cards import render_metric_cards
from components.sidebar import render_sidebar
from components.date_filter import render_date_filter
from components.heat_layer import render_heat_layer

from backend.analysis import location_summary, quality_warnings
from backend.report import build_pdf


# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Urban Heat Island Analysis",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------
# SESSION STATE INITIALIZATION
# --------------------------------

if "validated_df" not in st.session_state:
    st.session_state["validated_df"] = None

# Start with the satellite data, so visitors see results without uploading
DEFAULT_DATA = Path(__file__).parent / "data" / "bengaluru_surface_temperature.csv"

if st.session_state["validated_df"] is None and DEFAULT_DATA.exists():
    default_df, default_errors = validate_csv(BytesIO(DEFAULT_DATA.read_bytes()))

    if not default_errors:
        st.session_state["validated_df"] = default_df
        st.session_state["uploaded_file_name"] = DEFAULT_DATA.name


# --------------------------------
# THEME
# --------------------------------

apply_theme()


# --------------------------------
# SIDEBAR NAVIGATION
# --------------------------------

selected_page = render_sidebar()

# Dataset limited to the dates chosen in the sidebar
page_df = render_date_filter(st.session_state["validated_df"])

# Filled at the end, so a rejected upload is reported on every page
upload_notice = st.empty()


# --------------------------------
# OVERVIEW PAGE
# --------------------------------

if selected_page == "Overview":

    render_hero(st.session_state["validated_df"])

    # Filled after any upload is processed
    cards = st.empty()

    st.divider()

    # CSV Data Upload

    # Remembered so a rejected file does not replace the current name
    previous_name = st.session_state.get("uploaded_file_name")

    with st.expander("Use your own dataset"):
        uploaded_file = render_data_upload()

    if uploaded_file is not None:

        df, errors = validate_csv(uploaded_file)

        if errors:

            # Keep the data already loaded
            st.session_state["uploaded_file_name"] = previous_name
            st.session_state["rejected_file"] = uploaded_file.name

            st.error("Dataset validation failed.")

            for error in errors:
                st.warning(error)

        else:

            st.session_state.pop("rejected_file", None)
            st.success("Dataset validation successful!")

            df = df.drop_duplicates().reset_index(drop=True)
            st.session_state["validated_df"] = df

            render_dataset_info(uploaded_file)

            render_dataset_summary(df)

    df = st.session_state["validated_df"]

    with cards.container():

        if df is None:
            render_metric_cards()

        else:
            render_overview_stats(df)

            if st.session_state.get("uploaded_file_name") == DEFAULT_DATA.name:
                render_method_note(df)

    # Currently Loaded Dataset

    stored_df = st.session_state.get("validated_df")
    stored_filename = st.session_state.get("uploaded_file_name")

    if stored_df is not None:

        st.divider()

        st.subheader("Currently Loaded Dataset")

        st.success("A validated dataset is currently available.")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**File Name**")
            st.write(
                stored_filename
                if stored_filename
                else "Filename unavailable"
            )

        with col2:
            st.write("**Total Records**")
            st.write(len(stored_df))

        # Data quality warnings

        for message in quality_warnings(stored_df):
            st.warning(message)

        # Downloadable location report

        report = location_summary(stored_df)

        st.download_button(
            "Download location report (PDF)",
            data=build_pdf(report),
            file_name="location_report.pdf",
            mime="application/pdf"
        )


# --------------------------------
# VISUALIZATIONS PAGE
# --------------------------------

elif selected_page == "Visualizations":

    df = page_df

    render_visualization_page(df)


# --------------------------------
# HEAT MAP PAGE
# --------------------------------

elif selected_page == "Bengaluru Heat Map":

    df = page_df

    render_heat_map_page(df)

    render_heat_layer(page_df)


# --------------------------------
# RECOMMENDATIONS PAGE
# --------------------------------

elif selected_page == "Recommendations":

    df = page_df

    render_recommendations_page(df)


# --------------------------------
# ABOUT PAGE
# --------------------------------

elif selected_page == "About":

    render_about_page()


# --------------------------------
# REJECTED UPLOAD NOTICE
# --------------------------------

if st.session_state.get("rejected_file"):
    upload_notice.warning(
        f"{st.session_state['rejected_file']} was not accepted. "
        f"You are still seeing {st.session_state.get('uploaded_file_name')}. "
        "Upload a valid file or refresh the page."
    )