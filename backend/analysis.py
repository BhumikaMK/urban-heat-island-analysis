"""Temperature analysis. Plain pandas, no Streamlit code here."""

import pandas as pd


def area_averages(df):
    """Average built-up and green temperatures, and the gap between them."""
    means = df.groupby("area_type")["temperature_c"].mean()
    built_up = means.get("Built-up")
    green = means.get("Green")

    difference = None
    if built_up is not None and green is not None:
        difference = built_up - green

    return {"built_up": built_up, "green": green, "difference": difference}


def filter_data(df, location="All Locations", area_type="All Areas"):
    """Return only the rows matching the dropdown choices."""
    if location != "All Locations":
        df = df[df["location"] == location]
    if area_type != "All Areas":
        df = df[df["area_type"] == area_type]
    return df


def location_summary(df):
    """One row per location, hottest gap first."""
    table = df.pivot_table(
        index="location",
        columns="area_type",
        values="temperature_c",
        aggfunc="mean",
    ).reindex(columns=["Built-up", "Green"])

    table["Difference"] = table["Built-up"] - table["Green"]
    return table.sort_values("Difference", ascending=False).reset_index()


def daily_trend(df):
    """Average temperature per date for each area type."""
    return df.pivot_table(
        index="date",
        columns="area_type",
        values="temperature_c",
        aggfunc="mean",
    )


def clean_data(df):
    """Remove rows that are exact copies."""
    return df.drop_duplicates().reset_index(drop=True)


def quality_warnings(df):
    """Problems that don't block the upload but could mislead."""
    warnings = []

    types = df.groupby("location")["area_type"].nunique()
    for location in types[types < 2].index:
        warnings.append(f"{location} needs both Built-up and Green readings.")

    # Rough box around Bengaluru
    inside = (
        df["latitude"].between(12.7, 13.3)
        & df["longitude"].between(77.3, 77.9)
    )
    if not inside.all():
        warnings.append(f"{(~inside).sum()} record(s) are outside Bengaluru.")

    return warnings