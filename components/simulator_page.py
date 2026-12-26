import streamlit as st

from backend.simulator import estimate_cooling, simulate


def render_simulator_page(df=None):

    st.title("🌲 Cooling Impact Simulator")

    st.caption(
        "Estimate how extra tree canopy could cool built-up areas."
    )

    st.divider()

    if df is None or df.empty or not (df["area_type"] == "Built-up").any():
        st.warning(
            "Please upload a dataset with built-up readings "
            "from the Overview page."
        )
        return

    extra = st.slider(
        "Increase in tree canopy cover (percentage points)",
        min_value=0,
        max_value=30,
        value=10,
        step=5
    )

    table = simulate(df, extra)

    col1, col2, col3 = st.columns(3)

    col1.metric("Current built-up average", f"{table['Current'].mean():.1f} °C")
    col2.metric("Estimated average", f"{table['Estimated'].mean():.1f} °C")
    col3.metric("Estimated cooling", f"{estimate_cooling(extra):.1f} °C")

    st.subheader("Location-wise estimate (°C)")

    st.bar_chart(table, stack=False)
    st.dataframe(table.round(1))

    st.info(
        "This is a rough estimate, not a prediction. It uses about 0.3 °C "
        "of air cooling per 10 points of extra tree canopy, from a review of "
        "modelling studies for clear summer afternoons (Krayenhoff et al., "
        "2021, Environmental Research Letters). It is not specific to "
        "Bengaluru."
    )