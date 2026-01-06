from __future__ import annotations
import sqlite3
from pathlib import Path
from typing import Any, Iterable

class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def connect(self) -> sqlite3.Connection:
        if self.db_path != ":memory:":
            p = Path(self.db_path)
            if not p.exists():
                raise FileNotFoundError(f"Database file not found: {p.resolve()}")
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def query(self, sql: str, params: Iterable[Any] = ()) -> list[sqlite3.Row]:
        with self.connect() as conn:
            return conn.execute(sql, tuple(params)).fetchall()

    def distinct_values(self, table: str, column: str) -> list[str]:
        sql = (
            f"SELECT DISTINCT {column} AS v "
            f"FROM {table} "
            f"WHERE {column} IS NOT NULL AND TRIM({column}) != '' "
            f"ORDER BY v"
        )
        return [str(r["v"]) for r in self.query(sql)]
