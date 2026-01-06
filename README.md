# Fromelles Search App (PyQt6)

Local PyQt6 desktop app for searching a single-table SQLite DB (`pb.db`) and exporting results to DOCX.

- Table: `residential`
- Surname required; optional first initial is appended to `surname` in the DB.

## Run (dev)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -U pip
pip install -e ".[dev]"
python -m fromelles_search.main
```

DB path:
- default: `pb.db` in working dir
- override: `$env:FROMELLES_DB_PATH="C:\path\to\pb.db"`
