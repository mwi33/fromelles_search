from __future__ import annotations
from docx import Document

def export_results_to_docx(filepath: str, columns: list[str], rows: list[dict], title: str) -> None:
    doc = Document()
    doc.add_heading(title, level=1)
    doc.add_paragraph(f"Results: {len(rows)}")

    table = doc.add_table(rows=1, cols=len(columns))
    hdr = table.rows[0].cells
    for i, c in enumerate(columns):
        hdr[i].text = c.replace("_", " ").title()

    for row in rows:
        cells = table.add_row().cells
        for i, c in enumerate(columns):
            v = row.get(c, "")
            cells[i].text = "" if v is None else str(v)

    doc.save(filepath)
