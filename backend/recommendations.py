"""Priority and suggested action per location."""

import pandas as pd

from backend.analysis import location_summary


def advise(gap):
    """Project rule: 6 °C or more is High, 4 to 6 is Medium, below 4 is Low."""
    if pd.isna(gap):
        return "Unknown", "Collect both built-up and green readings"
    gap = round(gap, 1)
    if gap >= 6:
        return "High", "Plant trees and add cool roofs"
    if gap >= 4:
        return "Medium", "Add street trees and shade"
    return "Low", "Protect green cover and keep monitoring"


def get_recommendations(df):
    """One row per location, largest gap first."""
    table = location_summary(df)
    advice = [advise(gap) for gap in table["Difference"]]
    table["Priority"] = [priority for priority, _ in advice]
    table["Action"] = [action for _, action in advice]
    return table[["location", "Difference", "Priority", "Action"]]