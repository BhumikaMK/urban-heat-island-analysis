"""City-wide surface temperature layer."""

from pathlib import Path

import pandas as pd
import pydeck as pdk
import streamlit as st

GRID_FILE = Path(__file__).parent.parent / "data" / "bengaluru_heat_grid.csv"


def _colour(share):
    """Blue (0) to yellow (0.5) to red (1)."""
    blue, yellow, red = (44, 123, 182), (255, 221, 90), (189, 0, 38)
    low, high = (blue, yellow) if share < 0.5 else (yellow, red)
    mix = share * 2 if share < 0.5 else share * 2 - 1
    return [int(a + (b - a) * mix) for a, b in zip(low, high)]


def render_heat_layer():

    st.divider()
    st.subheader("City Heat Layer")

    if not GRID_FILE.exists():
        st.info("Add data/bengaluru_heat_grid.csv to see the city heat layer.")
        return

    grid = pd.read_csv(GRID_FILE).dropna()

    # Ignore the extreme 2% at each end so the colours stay readable
    low = grid["temperature_c"].quantile(0.02)
    high = grid["temperature_c"].quantile(0.98)
    share = ((grid["temperature_c"] - low) / max(high - low, 0.1)).clip(0, 1)

    grid["colour"] = share.apply(_colour)
    grid["temperature_c"] = grid["temperature_c"].round(1)

    layer = pdk.Layer(
        "ScatterplotLayer",
        data=grid,
        get_position="[longitude, latitude]",
        get_fill_color="colour",
        get_radius=300,
        opacity=0.55,
        pickable=True
    )

    st.pydeck_chart(pdk.Deck(
        layers=[layer],
        initial_view_state=pdk.ViewState(
            latitude=grid["latitude"].mean(),
            longitude=grid["longitude"].mean(),
            zoom=10
        ),
        tooltip={"text": "{temperature_c} °C"},
        map_style=None
    ))

    st.caption(
        f"Blue: {low:.1f} °C or cooler. Yellow: {(low + high) / 2:.1f} °C. "
        f"Red: {high:.1f} °C or hotter."
    )
    st.caption(
        "Average Landsat land surface temperature, March to May 2026, in "
        "cells of about 500 m. This is ground and roof temperature, not air "
        "temperature, and the date range filter does not change it."
    )