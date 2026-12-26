from html import escape

import streamlit as st

from backend.analysis import location_summary
from backend.geospatial import get_hotspots
from backend.recommendations import get_recommendations
from backend.report import build_pdf

INTERVENTIONS = [
    ("🌳 Urban greening",
     "Plant roadside trees, link parks into green corridors, add rooftop gardens."),
    ("🏢 Cooler buildings",
     "Use reflective or green roofs and improve ventilation."),
    ("🛣️ Cool infrastructure",
     "Use cool pavements and shade walking routes."),
    ("💧 Water and land",
     "Protect lakes, natural drainage and existing green cover."),
]


def _cards(items):
    html = "".join(
        f'<div class="card {kind}"><small>{escape(top)}</small>'
        f'<b>{escape(head)}</b>{escape(body)}</div>'
        for kind, top, head, body in items
    )
    st.markdown(f'<div class="cards">{html}</div>', unsafe_allow_html=True)


def render_recommendations_page(df=None):

    st.title("Recommendations")

    if df is None or df.empty:
        st.warning("Please upload a temperature dataset on the Overview page.")
        return

    st.caption(
        "Rule-based advice from the built-up minus green gap. High: 6 °C or "
        "more. Medium: 4 to 6 °C. Low: under 4 °C. These are project limits, "
        "not a scientific standard."
    )

    summary = location_summary(df)
    details = summary.set_index("location")

    st.subheader("Priority by location")
    items = []
    for row in get_recommendations(df).itertuples():
        values = details.loc[row.location]
        head = f"{row.Priority} priority"
        body = row.Action + "."
        if row.Priority != "Unknown":
            body += (
                f" Built-up {values['Built-up']:.1f} °C, green "
                f"{values['Green']:.1f} °C, gap {row.Difference:.1f} °C."
            )
        items.append((row.Priority, row.location, head, body))
    _cards(items)

    st.subheader("Possible interventions")
    _cards([("", "Option", title, text) for title, text in INTERVENTIONS])

    st.subheader("Supporting data")
    left, right = st.columns(2)
    left.write("Location comparison (°C)")
    left.dataframe(summary.round(1), hide_index=True)
    right.write("Built-up hotspots, hottest first (°C)")
    right.dataframe(
        get_hotspots(df)[["location", "temperature_c"]].round(1),
        hide_index=True
    )
    st.caption(
        f"{len(df)} readings from {df['location'].nunique()} locations, "
        f"ranging from {df['temperature_c'].min():.1f} to "
        f"{df['temperature_c'].max():.1f} °C."
    )

    st.download_button(
        "Download analysis report (PDF)",
        data=build_pdf(summary),
        file_name="environmental_analysis_report.pdf",
        mime="application/pdf"
    )