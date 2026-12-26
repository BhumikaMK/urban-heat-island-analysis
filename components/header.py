from base64 import b64encode
from pathlib import Path

import streamlit as st

# Real satellite image of Bengaluru; the plain hero is used without it
PHOTO = Path(__file__).parent.parent / "data" / "bengaluru_satellite.jpg"


def render_header():

    style, credit = "", ""

    if PHOTO.exists():
        image = b64encode(PHOTO.read_bytes()).decode()
        style = (
            "background: linear-gradient(90deg, rgba(8,14,30,.93), "
            "rgba(8,14,30,.45)), url(data:image/jpeg;base64,"
            f"{image}) center / cover"
        )
        credit = "<p><small>Image: Copernicus Sentinel-2, 2026</small></p>"

    st.markdown(
        f"""
        <div class="hero" style="{style}">
            <h1>Urban Heat Intelligence</h1>
            <h2>Understanding Bengaluru's Urban Heat Island Effect</h2>
            <p>Compare surface temperatures of built-up and green
            sites, see how they change over time and find where
            cooling measures may be needed.</p>
            {credit}
        </div>
        """,
        unsafe_allow_html=True
    )
    st.write("")