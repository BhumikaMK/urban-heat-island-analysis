
from components.dataset_info import render_dataset_info
from components.data_upload import render_data_upload
from components.dataset_summary import render_dataset_summary
from components.header import render_header
from utils.validation import validate_csv
from components.about_page import render_about_page
from components.recommendations_page import render_recommendations_page
from components.heat_map_page import render_heat_map_page
from components.visualization_page import render_visualization_page
from components.metric_cards import render_metric_cards
from components.sidebar import render_sidebar

import streamlit as st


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


# --------------------------------
# CUSTOM CSS
# --------------------------------

st.markdown(
    """
    <style>

    .stApp {
        background-color: #F7FAF7;
    }

    h1, h2, h3 {
        color: #234B35;
    }

    [data-testid="stMetric"] {
        background-color: #EAF2EB;
        padding: 22px;
        border-radius: 14px;
        border: 1px solid #D5E5D8;
    }

    [data-testid="stMetricValue"] {
        color: #234B35;
        font-weight: 700;
    }

    [data-testid="stSidebar"] {
        background-color: #EDF4EE;
    }

    hr {
        border-color: #D5E5D8;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# --------------------------------
# SIDEBAR NAVIGATION
# --------------------------------

selected_page = render_sidebar()


# --------------------------------
# OVERVIEW PAGE
# --------------------------------

if selected_page == "Overview":

    render_header()

    render_metric_cards()

    st.divider()

    st.subheader("Project Overview")

    st.write(
        """
        Urban Heat Island is a phenomenon in which
        urban areas experience higher temperatures
        than surrounding less-developed areas.

        This application analyses temperature patterns,
        compares built-up and green areas and provides
        environmental insights for sustainable urban planning.
        """
    )

    st.divider()

    # CSV Data Upload

    uploaded_file = render_data_upload()

    if uploaded_file is not None:

        df, errors = validate_csv(uploaded_file)

        if errors:

            st.session_state["validated_df"] = None

            st.error("Dataset validation failed.")

            for error in errors:
                st.warning(error)

        else:

            st.success("Dataset validation successful!")

            st.session_state["validated_df"] = df

            render_dataset_info(uploaded_file)

            render_dataset_summary(df)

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


# --------------------------------
# VISUALIZATIONS PAGE
# --------------------------------

elif selected_page == "Visualizations":

    df = st.session_state.get("validated_df")

    render_visualization_page(df)


# --------------------------------
# HEAT MAP PAGE
# --------------------------------

elif selected_page == "Bengaluru Heat Map":

    df = st.session_state.get("validated_df")

    render_heat_map_page(df)


# --------------------------------
# RECOMMENDATIONS PAGE
# --------------------------------

elif selected_page == "Recommendations":

    df = st.session_state.get("validated_df")

    render_recommendations_page(df)


# --------------------------------
# ABOUT PAGE
# --------------------------------

elif selected_page == "About":

    render_about_page()
