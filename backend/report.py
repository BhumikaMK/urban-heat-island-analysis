"""Builds the PDF version of the location report."""

from datetime import date

import pandas as pd
from fpdf import FPDF

from backend.recommendations import advise

# Bar colours (red, green, blue)
BUILT_UP = (200, 90, 60)
GREEN = (70, 140, 90)


def _text(value):
    # The built-in PDF fonts only handle Latin characters
    return str(value).encode("latin-1", "replace").decode("latin-1")


def _number(value):
    return "-" if pd.isna(value) else f"{value:.1f}"


def _line(pdf, text, size=10, style=""):
    pdf.set_font("Helvetica", style, size)
    pdf.multi_cell(0, size * 0.6, text, new_x="LMARGIN", new_y="NEXT")


def _heading(pdf, text):
    # Start a new page if the heading would be left alone at the bottom
    if pdf.will_page_break(30):
        pdf.add_page()
    pdf.ln(5)
    _line(pdf, text, 13, "B")
    pdf.ln(1)


def _table(pdf, titles, widths, rows):
    pdf.set_fill_color(255, 255, 255)  # undo the chart colours
    pdf.set_font("Helvetica", size=10)
    with pdf.table(col_widths=widths, text_align="CENTER") as table:
        for values in [titles] + rows:
            row = table.row()
            for value in values:
                row.cell(value)


def _chart(pdf, summary):
    """Horizontal bars: built-up and green temperature for each location."""
    highest = summary[["Built-up", "Green"]].max().max()
    if pd.isna(highest) or highest <= 0:
        return

    _heading(pdf, "Temperature comparison (°C)")

    for label, colour in [("Built-up", BUILT_UP), ("Green", GREEN)]:
        pdf.set_fill_color(*colour)
        pdf.rect(pdf.get_x(), pdf.get_y() + 1, 4, 4, style="F")
        pdf.set_x(pdf.get_x() + 6)
        pdf.set_font("Helvetica", size=9)
        pdf.cell(25, 6, label)
    pdf.ln(9)

    for _, item in summary.iterrows():
        if pdf.will_page_break(14):
            pdf.add_page()
        top = pdf.get_y()

        pdf.set_font("Helvetica", size=9)
        pdf.cell(40, 10, _text(item["location"])[:22])

        for offset, (column, colour) in enumerate(
            [("Built-up", BUILT_UP), ("Green", GREEN)]
        ):
            value = item[column]
            if pd.isna(value):
                continue
            width = max(value, 0) / highest * 120
            pdf.set_fill_color(*colour)
            pdf.rect(52, top + offset * 5, width, 4.5, style="F")
            pdf.set_xy(54 + width, top + offset * 5)
            pdf.cell(15, 4.5, _number(value))

        pdf.set_xy(pdf.l_margin, top + 13)


def build_pdf(summary):
    """Turn the location_summary table into PDF bytes."""
    pdf = FPDF()
    pdf.add_page()

    _line(pdf, "Urban Heat Island - Location Report", 16, "B")
    _line(pdf, f"Generated on {date.today():%d %b %Y}")

    _heading(pdf, "Location comparison")
    _table(
        pdf,
        ["Location", "Built-up (°C)", "Green (°C)", "Difference (°C)"],
        (40, 25, 25, 25),
        [
            [_text(item["location"])]
            + [_number(item[c]) for c in ["Built-up", "Green", "Difference"]]
            for _, item in summary.iterrows()
        ],
    )

    _chart(pdf, summary)

    hotspots = summary.dropna(subset=["Built-up"]).sort_values(
        "Built-up", ascending=False
    )
    if not hotspots.empty:
        _heading(pdf, "Built-up hotspots (hottest first)")
        for rank, (_, item) in enumerate(hotspots.head(5).iterrows(), start=1):
            _line(pdf, f"{rank}. {_text(item['location'])}: "
                       f"{_number(item['Built-up'])} °C")

    _heading(pdf, "Recommendations")
    rows = []
    for _, item in summary.iterrows():
        priority, action = advise(item["Difference"])
        rows.append([_text(item["location"]), priority, action])
    _table(pdf, ["Location", "Priority", "Suggested action"], (30, 18, 62), rows)

    pdf.ln(3)
    _line(pdf, "Difference = built-up average minus green average. "
               "Priority: 6 °C or more is High, 4 to 6 °C is Medium, below "
               "4 °C is Low. These are project rules, not a scientific standard.", 9)

    return bytes(pdf.output())