"""Overview indicators and findings, calculated from the dataset."""

from html import escape

import streamlit as st

from backend.analysis import area_averages, daily_trend, location_summary


def _temp(value):
    return "-- °C" if value is None else f"{value:.1f} °C"


def render_overview_stats(df):

    averages = area_averages(df)
    cols = st.columns(5)
    cards = [
        (":material/apartment: Built-up", _temp(averages["built_up"])),
        (":material/park: Green", _temp(averages["green"])),
        (":material/thermostat: Difference", _temp(averages["difference"])),
        (":material/database: Readings", len(df)),
        (":material/trending_up: Highest", _temp(df["temperature_c"].max())),
    ]
    monthly = df.pivot_table(
        index=df["date"].dt.to_period("M"), columns="area_type",
        values="temperature_c", aggfunc="mean"
    ).reindex(columns=["Built-up", "Green"])
    changes = [None] * 5
    if len(monthly) > 1:
        monthly["Gap"] = monthly["Built-up"] - monthly["Green"]
        first, last = monthly.iloc[0], monthly.iloc[-1]
        month = monthly.index[0].strftime("%b")
        for i, name in enumerate(["Built-up", "Green", "Gap"]):
            change = last[name] - first[name]
            if change == change:  # skips missing values
                changes[i] = f"{change:+.1f} °C since {month}"

    for col, (label, value), change in zip(cols, cards, changes):
        col.metric(label, value, change, delta_color="inverse")

    st.subheader("Environmental insights")
    findings = []

    gap = averages["difference"]
    if gap is not None:
        word = "warmer" if gap >= 0 else "cooler"
        findings.append(
            f"Built-up readings average **{abs(gap):.1f} °C {word}** "
            "than green readings."
        )

    table = location_summary(df).dropna(subset=["Difference"])
    if len(table) > 1:
        top, low = table.iloc[0], table.iloc[-1]
        findings.append(
            f"The built-up minus green gap ranges from "
            f"**{low['Difference']:.1f} °C** ({low['location']}) to "
            f"**{top['Difference']:.1f} °C** ({top['location']})."
        )

    days = daily_trend(df)
    if {"Built-up", "Green"}.issubset(days.columns):
        both = days.dropna(subset=["Built-up", "Green"])
        if len(both) > 1:
            warmer = (both["Built-up"] > both["Green"]).sum()
            findings.append(
                f"The built-up average was higher on **{warmer} of "
                f"{len(both)} dates** that have both types."
            )

    months = df.groupby(df["date"].dt.to_period("M"))["temperature_c"].mean()
    if len(months) > 1:
        findings.append(
            f"The average went from **{months.iloc[0]:.1f} °C** in "
            f"{months.index[0].strftime('%B')} to "
            f"**{months.iloc[-1]:.1f} °C** in "
            f"{months.index[-1].strftime('%B')}."
        )

    titles = {"Built-up readings": "Built-up vs green",
              "The built-up minus": "Gap by location",
              "The built-up average": "How often",
              "The average went": "Change over time"}
    html = ""
    for text in findings:
        title = next(t for k, t in titles.items() if text.startswith(k))
        parts = escape(text).split("**")
        body = "".join(
            f"<strong>{part}</strong>" if i % 2 else part
            for i, part in enumerate(parts)
        )
        html += f'<div class="card"><small>{title}</small>{body}</div>'
    st.markdown(f'<div class="cards">{html}</div>', unsafe_allow_html=True)


def render_method_note(df):
    sites = df[["location", "area_type", "latitude", "longitude"]].drop_duplicates()
    built_up = (sites["area_type"] == "Built-up").sum()
    green = (sites["area_type"] == "Green").sum()
    with st.expander("Data source and method"):
        st.markdown(
            "- **Source:** Landsat 8 and 9 Collection 2 Level 2, through "
            "Google Earth Engine, March to May 2026.\n"
            "- **Measure:** land surface temperature (ground and roofs), "
            "not air temperature.\n"
            f"- **Sampling:** {built_up} built-up and {green} green points "
            f"across {sites['location'].nunique()} locations; "
            "cloudy readings removed.\n"
            "- **Limit:** daytime passes and few points, so results do not "
            "represent whole neighbourhoods."
        )