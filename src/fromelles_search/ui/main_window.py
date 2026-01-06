from __future__ import annotations
from pathlib import Path

from PyQt6.QtCore import Qt, QSortFilterProxyModel, QSettings
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QComboBox, QPushButton, QTableView,
    QFileDialog, QMessageBox, QLabel
)

from fromelles_search.core.db import Database
from fromelles_search.core.search import SearchParams, build_search_query
from fromelles_search.core.models import ResultsTableModel
from fromelles_search.core.export_docx import export_results_to_docx
from fromelles_search.core.schema import COLUMNS, TABLE_NAME
from fromelles_search.ui.styles import DARK_STYLE
from fromelles_search.ui.help_viewer import HelpViewer


class MainWindow(QMainWindow):
    def __init__(self, db_path: str):
        super().__init__()
        self.setWindowTitle("Fromelles Search")
        self.resize(1200, 700)

        self.settings = QSettings("FromellesProject", "FromellesSearchApp")
        saved_db = self.settings.value("db_path", "", type=str)
        if saved_db:
            db_path = saved_db

        self.db_path = db_path
        self.db = Database(db_path)
        self.columns = COLUMNS
        self.current_rows: list[dict] = []

        self._build_menu()

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)

        title = QLabel("Fromelles Search")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        title.setStyleSheet("font-size: 26px; font-weight: 600; margin: 10px;")
        root.addWidget(title)

        search_row = QHBoxLayout()
        root.addLayout(search_row)

        self.surname_edit = QLineEdit()
        self.surname_edit.setPlaceholderText("Surname (required)")
        self.surname_edit.returnPressed.connect(self.on_search)

        self.initial_edit = QLineEdit()
        self.initial_edit.setPlaceholderText("First initial (optional)")
        self.initial_edit.setMaxLength(1)

        self.postcode_edit = QLineEdit()
        self.postcode_edit.setPlaceholderText("Postcode (optional)")

        self.type_combo = QComboBox()
        self.type_combo.addItems(["All"])

        self.search_btn = QPushButton("Search")
        self.search_btn.clicked.connect(self.on_search)

        self.clear_btn = QPushButton("Clear")
        self.clear_btn.clicked.connect(self.on_clear)

        self.export_btn = QPushButton("Export to DOCX")
        self.export_btn.clicked.connect(self.on_export)
        self.export_btn.setEnabled(False)

        search_row.addWidget(self.surname_edit, 3)
        search_row.addWidget(self.initial_edit, 1)
        search_row.addWidget(self.postcode_edit, 1)
        search_row.addWidget(self.type_combo, 1)
        search_row.addWidget(self.search_btn, 1)
        search_row.addWidget(self.clear_btn, 1)
        search_row.addWidget(self.export_btn, 1)

        self.table = QTableView()
        self.table.setSortingEnabled(True)
        self.table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableView.SelectionMode.ExtendedSelection)
        self.table.setEditTriggers(QTableView.EditTrigger.NoEditTriggers)
        root.addWidget(self.table, 1)

        self.model = ResultsTableModel(self.columns, [])
        self.proxy = QSortFilterProxyModel(self)
        self.proxy.setSourceModel(self.model)
        self.proxy.setSortCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.table.setModel(self.proxy)

        self.statusBar().showMessage(f"DB: {Path(self.db_path).name}")
        self.setStyleSheet(DARK_STYLE)

        self._populate_type_filter()

    def _build_menu(self) -> None:
        menubar = self.menuBar()

        file_menu = menubar.addMenu("&File")
        open_db = QAction("Open Database...", self)
        open_db.triggered.connect(self.on_open_database)
        file_menu.addAction(open_db)
        file_menu.addSeparator()
        file_menu.addAction(QAction("Exit", self, triggered=self.close))

        help_menu = menubar.addMenu("&Help")
        help_menu.addAction(QAction("User Guide", self, triggered=self.on_user_guide))
        help_menu.addAction(QAction("About", self, triggered=self.on_about))

    def _populate_type_filter(self) -> None:
        try:
            values = self.db.distinct_values(TABLE_NAME, "type")
            self.type_combo.blockSignals(True)
            self.type_combo.clear()
            self.type_combo.addItem("All")
            for v in values:
                self.type_combo.addItem(v)
            self.type_combo.blockSignals(False)
        except Exception:
            self.type_combo.clear()
            self.type_combo.addItem("All")

    def on_open_database(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Select SQLite database", str(Path.cwd()),
            "SQLite DB (*.db *.sqlite *.sqlite3);;All files (*.*)"
        )
        if not path:
            return
        try:
            self.db_path = path
            self.db = Database(path)
            self.settings.setValue("db_path", path)
            self._populate_type_filter()
            self.statusBar().showMessage(f"DB: {Path(self.db_path).name}")
        except Exception as e:
            QMessageBox.critical(self, "Database error", str(e))

    def on_user_guide(self) -> None:
        candidate = Path.cwd() / "docs" / "USER_GUIDE.md"
        HelpViewer(str(candidate), parent=self).exec()

    def on_about(self) -> None:
        QMessageBox.information(self, "About", "Fromelles Search\n\nLocal SQLite search + DOCX export.")

    def on_search(self) -> None:
        try:
            params = SearchParams(
                surname=self.surname_edit.text(),
                first_initial=self.initial_edit.text() or None,
                postcode=self.postcode_edit.text() or None,
                type_value=self.type_combo.currentText(),
            )
            sql, qparams = build_search_query(params)
            rows = self.db.query(sql, qparams)
            self.current_rows = [dict(r) for r in rows]

            self.model = ResultsTableModel(self.columns, self.current_rows)
            self.proxy.setSourceModel(self.model)
            self.table.resizeColumnsToContents()

            self.export_btn.setEnabled(bool(self.current_rows))
            self.statusBar().showMessage(f"Results: {len(self.current_rows)}")
        except Exception as e:
            QMessageBox.warning(self, "Search error", str(e))

    def on_clear(self) -> None:
        self.surname_edit.clear()
        self.initial_edit.clear()
        self.postcode_edit.clear()
        self.type_combo.setCurrentIndex(0)
        self.current_rows = []
        self.model = ResultsTableModel(self.columns, [])
        self.proxy.setSourceModel(self.model)
        self.export_btn.setEnabled(False)
        self.statusBar().showMessage("Ready")

    def _visible_rows_in_proxy_order(self) -> list[dict]:
        out: list[dict] = []
        for r in range(self.proxy.rowCount()):
            src = self.proxy.mapToSource(self.proxy.index(r, 0))
            out.append(self.model.rows()[src.row()])
        return out

    def on_export(self) -> None:
        if self.proxy.rowCount() == 0:
            return
        filepath, _ = QFileDialog.getSaveFileName(self, "Export results to DOCX", "results.docx", "Word Document (*.docx)")
        if not filepath:
            return
        try:
            surname = self.surname_edit.text().strip()
            rows = self._visible_rows_in_proxy_order()
            export_results_to_docx(filepath, self.columns, rows, f"Fromelles Search Results — {surname}")
            self.statusBar().showMessage(f"Exported: {filepath}")
        except Exception as e:
            QMessageBox.critical(self, "Export error", str(e))
