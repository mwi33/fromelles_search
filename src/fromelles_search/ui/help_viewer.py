from __future__ import annotations
from pathlib import Path
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTextEdit, QPushButton

class HelpViewer(QDialog):
    def __init__(self, markdown_path: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle("User Guide")
        self.resize(900, 650)

        layout = QVBoxLayout(self)
        text = QTextEdit()
        text.setReadOnly(True)
        text.setAcceptRichText(False)

        p = Path(markdown_path)
        text.setPlainText(p.read_text(encoding="utf-8") if p.exists() else f"User guide not found: {p}")

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.close)

        layout.addWidget(text)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)
