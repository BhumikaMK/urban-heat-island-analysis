"""Builds the PDF version of the location report."""

from datetime import date

import pandas as pd
from fpdf import FPDF


def _text(value):
    # The built-in PDF fonts only handle Latin characters
    return str(value).encode("latin-1", "replace").decode("latin-1")


def _number(value):
    return "-" if pd.isna(value) else f"{value:.1f}"


def build_pdf(summary):
    """Turn the location_summary table into PDF bytes."""
    pdf = FPDF()
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "Urban Heat Island - Location Report",
             new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", size=10)
    pdf.cell(0, 8, f"Generated on {date.today():%d %b %Y}",
             new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    with pdf.table(col_widths=(40, 25, 25, 25), text_align="CENTER") as table:
        header = table.row()
        for title in ["Location", "Built-up (°C)", "Green (°C)", "Difference (°C)"]:
            header.cell(title)

        for _, item in summary.iterrows():
            row = table.row()
            row.cell(_text(item["location"]))
            for column in ["Built-up", "Green", "Difference"]:
                row.cell(_number(item[column]))

    pdf.ln(4)
    pdf.multi_cell(0, 6, "Difference = built-up average minus green average.")

    return bytes(pdf.output())