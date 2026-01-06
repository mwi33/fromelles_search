from __future__ import annotations
from dataclasses import dataclass
from fromelles_search.core.schema import TABLE_NAME, COLUMNS

@dataclass(frozen=True)
class SearchParams:
    surname: str
    first_initial: str | None = None
    postcode: str | None = None
    type_value: str | None = None

def build_search_query(p: SearchParams) -> tuple[str, list]:
    surname = p.surname.strip()
    if not surname:
        raise ValueError("Surname is required.")

    where = ["LOWER(surname) LIKE LOWER(?)"]
    params: list = [f"{surname}%"]

    if p.first_initial:
        fi = p.first_initial.strip()[:1]
        where.append("(LOWER(surname) LIKE LOWER(?) OR LOWER(surname) LIKE LOWER(?))")
        params.append(f"{surname} {fi}%")
        params.append(f"{surname}{fi}%")

    if p.postcode:
        where.append("postcode = ?")
        params.append(p.postcode.strip())

    if p.type_value and p.type_value != "All":
        where.append("type = ?")
        params.append(p.type_value)

    cols = ", ".join(COLUMNS)
    sql = (
        f"SELECT {cols} "
        f"FROM {TABLE_NAME} "
        f"WHERE {' AND '.join(where)} "
        f"ORDER BY surname "
        f"LIMIT 5000"
    )
    return sql, params
