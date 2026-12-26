import streamlit as st


ICONS = {
    "Overview": "dashboard",
    "Visualizations": "monitoring",
    "Bengaluru Heat Map": "map",
    "Recommendations": "eco",
    "About": "info"
}


def render_sidebar():

    with st.sidebar:

        st.markdown(
            '<div class="brand">Urban Heat Intelligence'
            '<span>Bengaluru</span></div>',
            unsafe_allow_html=True
        )

        st.divider()

        st.markdown("### Navigation")

        selected_page = st.radio(
            "Go to",
            [
                "Overview",
                "Visualizations",
                "Bengaluru Heat Map",
                "Recommendations",
                "About"
            ],
            label_visibility="collapsed",
            format_func=lambda page: f":material/{ICONS[page]}: {page}"
        )

        st.divider()

        st.caption("Urban Heat Island Analysis")
        st.caption("Bengaluru, Karnataka")

        return selected_page