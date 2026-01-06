import os
import sys
from PyQt6.QtWidgets import QApplication
from fromelles_search.ui.main_window import MainWindow

ENV_DB_VAR = "FROMELLES_DB_PATH"
DEFAULT_DB = "pb.db"

def main() -> int:
    app = QApplication(sys.argv)
    db_path = os.environ.get(ENV_DB_VAR, DEFAULT_DB)
    win = MainWindow(db_path=db_path)
    win.show()
    return app.exec()

if __name__ == "__main__":
    raise SystemExit(main())
