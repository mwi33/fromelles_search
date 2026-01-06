from fromelles_search.ui.main_window import MainWindow

def test_window_constructs(qtbot):
    win = MainWindow(db_path=":memory:")
    qtbot.addWidget(win)
    assert win is not None
