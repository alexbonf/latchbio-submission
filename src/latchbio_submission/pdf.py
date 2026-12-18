"""Turn the sections recorded by app.py into a PDF."""

import io
from pathlib import Path

import matplotlib
from fpdf import FPDF

FONTS = Path(matplotlib.get_data_path()) / "fonts/ttf"  # bundled with matplotlib, so the PDF looks the same on every computer
MUTED = (95, 95, 95)


class Report(FPDF):
    def footer(self):
        self.set_y(-12)
        self.set_font("serif", size=9)
        self.cell(0, 6, str(self.page_no()), align="C")


def build_pdf(title, blocks):
    """blocks is a list of (kind, content), where kind is heading, text, caption, figure or table."""
    pdf = Report(format="A4")
    pdf.add_font("serif", fname=FONTS / "STIXGeneral.ttf")
    pdf.add_font("serif", style="B", fname=FONTS / "STIXGeneralBol.ttf")
    pdf.add_font("symbols", fname=FONTS / "DejaVuSans.ttf")
    pdf.set_fallback_fonts(["symbols"], exact_match=False)
    pdf.set_title(title)
    pdf.set_margins(18, 16)
    pdf.set_auto_page_break(True, margin=18)
    pdf.add_page()
    pdf.set_font("serif", "B", 19)
    pdf.multi_cell(0, 9, title, align="L", new_x="LMARGIN", new_y="NEXT")

    def paragraphs(text, size, height):
        pdf.set_font("serif", size=size)
        for line in text.strip().splitlines():
            if line.strip():
                line = "• " + line[2:] if line.startswith("- ") else line
                pdf.multi_cell(0, height, line, align="L", markdown=True, new_x="LMARGIN", new_y="NEXT")
                pdf.ln(1.5)

    for i, (kind, content) in enumerate(blocks):
        if isinstance(content, str):
            content = content.replace("✅", "✓").replace("❌", "✗")
        if kind == "heading":
            # Keep a heading on the same page as the figure or table below it.
            needed = {"figure": 110, "table": 100}.get(blocks[i + 1][0] if i + 1 < len(blocks) else "", 35)
            if pdf.will_page_break(needed):
                pdf.add_page()
            pdf.ln(4)
            pdf.set_font("serif", "B", 14)
            pdf.cell(0, 8, content, new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)
        elif kind == "text":
            paragraphs(content, 11, 5.2)
        elif kind == "caption":
            pdf.ln(1)
            pdf.set_text_color(*MUTED)
            paragraphs(content, 9.5, 4.4)
            pdf.set_text_color(0)
        elif kind == "figure":
            png = io.BytesIO()
            content.savefig(png, format="png", dpi=200, bbox_inches="tight", facecolor="white")
            pdf.image(png, w=pdf.epw)
        elif kind == "table":
            pdf.set_font("serif", size=9.5)
            columns = [content.index.name or "", *content.columns]
            with pdf.table(col_widths=(1, *[3] * len(content.columns)), line_height=5.5, text_align="LEFT", borders_layout="HORIZONTAL_LINES") as table:
                table.row(columns)
                for index, values in zip(content.index, content.itertuples(index=False)):
                    table.row([str(v).replace("✅", "✓").replace("❌", "✗") for v in (index, *values)])
    return bytes(pdf.output())
