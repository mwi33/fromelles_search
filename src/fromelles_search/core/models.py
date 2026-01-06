from __future__ import annotations
from PyQt6.QtCore import QAbstractTableModel, Qt, QModelIndex

class ResultsTableModel(QAbstractTableModel):
    def __init__(self, columns: list[str], rows: list[dict]):
        super().__init__()
        self._columns = columns
        self._rows = rows

    def rowCount(self, parent=QModelIndex()) -> int:
        return len(self._rows)

    def columnCount(self, parent=QModelIndex()) -> int:
        return len(self._columns)

    def data(self, index: QModelIndex, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        if role == Qt.ItemDataRole.DisplayRole:
            key = self._columns[index.column()]
            v = self._rows[index.row()].get(key)
            return "" if v is None else str(v)
        return None

    def headerData(self, section: int, orientation: Qt.Orientation, role=Qt.ItemDataRole.DisplayRole):
        if role != Qt.ItemDataRole.DisplayRole:
            return None
        if orientation == Qt.Orientation.Horizontal:
            return self._columns[section].replace("_", " ").title()
        return str(section + 1)

    def rows(self) -> list[dict]:
        return self._rows
