import plotly.express as px
import streamlit as st

from backend.analysis import daily_trend, filter_data, location_summary

COLOURS = {"Built-up": "#f28c38", "Green": "#2ec4a6"}
TEMP = "Surface or recorded temperature (°C)"


def _show(fig, title):
    st.subheader(title)
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        legend_title_text="", margin=dict(t=40, b=10), height=380,
        legend=dict(orientation="h", y=1.12, x=0)
    )
    st.plotly_chart(fig, width="stretch")


def render_visualization_page(df=None):

    st.title("Temperature analysis")

    if df is None or df.empty:
        st.warning("Please upload a temperature dataset on the Overview page.")
        return

    col1, col2 = st.columns(2)
    location = col1.selectbox(
        "Select Location",
        ["All Locations"] + sorted(df["location"].unique().tolist())
    )
    area = col2.selectbox("Select Area Type", ["All Areas", "Built-up", "Green"])

    data = filter_data(df, location, area)
    if data.empty:
        st.warning("No records match the selected filters.")
        return

    a, b, c = st.columns(3)
    a.metric("Average", f"{data['temperature_c'].mean():.1f} °C")
    b.metric("Maximum", f"{data['temperature_c'].max():.1f} °C")
    c.metric("Minimum", f"{data['temperature_c'].min():.1f} °C")

    labels = {"temperature_c": TEMP, "value": TEMP, "area_type": "Area type",
              "date": "Date", "location": "Location"}

    means = data.groupby("area_type", as_index=False)["temperature_c"].mean()
    left, right = st.columns(2)
    with left:
        _show(px.bar(means, x="area_type", y="temperature_c",
                     color="area_type", color_discrete_map=COLOURS,
                     labels=labels), "Built-up vs green")
    with right:
        _show(px.box(data, x="area_type", y="temperature_c",
                     color="area_type", color_discrete_map=COLOURS,
                     points="all", labels=labels), "Temperature distribution")

    trend = px.line(daily_trend(data), markers=True,
                    color_discrete_map=COLOURS, labels=labels)
    trend.update_traces(connectgaps=True, hovertemplate="%{y:.1f} °C")
    trend.update_layout(hovermode="x unified")
    _show(trend, "Built-up and green temperatures over time")

    by_place = data.groupby(
        ["location", "area_type"], as_index=False)["temperature_c"].mean()
    _show(px.bar(by_place, x="location", y="temperature_c", color="area_type",
                 barmode="group", color_discrete_map=COLOURS, labels=labels),
          "Comparison by location")

    gaps = location_summary(data).dropna(subset=["Difference"])
    if not gaps.empty:
        _show(px.bar(gaps, x="Difference", y="location", orientation="h",
                     color_discrete_sequence=["#f28c38"],
                     labels={"Difference": "Built-up minus green (°C)",
                             "location": "Location"}),
              "Temperature difference")