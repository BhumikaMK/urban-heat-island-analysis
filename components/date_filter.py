"""Sidebar date range filter."""

import streamlit as st


def render_date_filter(df):
    """Return only the rows inside the chosen dates."""
    if df is None or df.empty:
        return df

    dates = df["date"].dt.date
    first, last = dates.min(), dates.max()

    if first == last:
        return df

    chosen = st.sidebar.date_input(
        "Date range",
        value=(first, last),
        min_value=first,
        max_value=last,
        # A new dataset with other dates gets a fresh picker
        key=f"date_range_{first}_{last}"
    )

    # Only the start date has been picked so far
    if len(chosen) != 2:
        st.sidebar.caption("Now pick the end date.")
        return df

    start, end = chosen
    filtered = df[(dates >= start) & (dates <= end)]

    st.sidebar.caption(
        f"{len(filtered)} of {len(df)} readings. "
        "Applies to charts, map and recommendations."
    )

    return filtered