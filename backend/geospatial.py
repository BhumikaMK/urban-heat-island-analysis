"""Map points and hotspots. Plain pandas, no Streamlit code here."""


def get_map_points(df):
    """Average temperature and coordinates per location and area type."""
    return df.groupby(["location", "area_type"], as_index=False)[
        ["latitude", "longitude", "temperature_c"]
    ].mean()


def get_hotspots(df):
    """Built-up locations, hottest first."""
    points = get_map_points(df)
    built_up = points[points["area_type"] == "Built-up"]
    return built_up.sort_values("temperature_c", ascending=False).reset_index(drop=True)