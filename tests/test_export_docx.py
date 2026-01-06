from pathlib import Path
from fromelles_search.core.export_docx import export_results_to_docx

def test_export_creates_file(tmp_path: Path):
    fp = tmp_path / "out.docx"
    export_results_to_docx(str(fp), ["surname"], [{"surname": "Smith"}], "Test")
    assert fp.exists()
