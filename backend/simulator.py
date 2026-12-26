"""Rough estimate of cooling from extra tree canopy.

Source: Krayenhoff et al. (2021), Environmental Research Letters 16, 053007.
About 0.3 °C lower air temperature for each 10 percentage point rise in
tree canopy cover (modelling studies, clear summer afternoons).
"""

COOLING_PER_10_POINTS = 0.3


def estimate_cooling(extra_canopy):
    """Estimated drop in °C for extra_canopy percentage points of trees."""
    return COOLING_PER_10_POINTS * extra_canopy / 10


def simulate(df, extra_canopy):
    """Current and estimated built-up temperature for each location."""
    built_up = df[df["area_type"] == "Built-up"]
    table = built_up.groupby("location")["temperature_c"].mean().to_frame("Current")
    table["Estimated"] = table["Current"] - estimate_cooling(extra_canopy)
    return table