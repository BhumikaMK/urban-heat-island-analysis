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


def render_heat_layer(sites=None):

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

    # Each value is the centre of a 500 m cell, so draw that cell
    half = 0.0022458
    grid["polygon"] = [
        [[x - half, y - half], [x + half, y - half],
         [x + half, y + half], [x - half, y + half]]
        for x, y in zip(grid["longitude"], grid["latitude"])
    ]
    grid["label"] = grid["temperature_c"].map("Cell average: {} °C".format)

    layer = pdk.Layer(
        "PolygonLayer",
        data=grid,
        get_polygon="polygon",
        get_fill_color="colour",
        stroked=False,
        opacity=0.6,
        pickable=True,
        auto_highlight=True
    )
    layers = [layer]

    if sites is not None and not sites.empty:
        points = sites.groupby(
            ["location", "area_type", "latitude", "longitude"],
            as_index=False)["temperature_c"].mean()
        points["label"] = [
            f"{r.location} ({r.area_type}): {r.temperature_c:.1f} °C average"
            for r in points.itertuples()
        ]
        points["colour"] = [
            [46, 196, 166] if kind == "Green" else [20, 20, 20]
            for kind in points["area_type"]
        ]
        layers.append(pdk.Layer(
            "ScatterplotLayer",
            data=points,
            get_position="[longitude, latitude]",
            get_fill_color="colour",
            get_line_color=[255, 255, 255],
            stroked=True,
            get_radius=250,
            radius_min_pixels=6,
            line_width_min_pixels=2,
            pickable=True
        ))

    st.pydeck_chart(pdk.Deck(
        layers=layers,
        initial_view_state=pdk.ViewState(
            latitude=grid["latitude"].mean(),
            longitude=grid["longitude"].mean(),
            zoom=10.3
        ),
        tooltip={"text": "{label}"},
        map_style=None
    ), height=600)

    st.markdown(
        '<div style="height:12px;border-radius:6px;background:'
        'linear-gradient(90deg,#2c7bb6,#ffdd5a,#bd0026)"></div>',
        unsafe_allow_html=True
    )
    st.caption(
        f"Blue: {low:.1f} °C or cooler. Yellow: {(low + high) / 2:.1f} °C. "
        f"Red: {high:.1f} °C or hotter."
    )
    st.caption(
        "Average Landsat land surface temperature, March to May 2026, in "
        "cells of about 500 m. This is ground and roof temperature, not air "
        "temperature, and the date range filter does not change it."
    )
    st.caption("Teal markers: green sites. Dark markers: built-up sites.")