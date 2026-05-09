import sys
from pathlib import Path

from PySide6.QtGui import QAction, QCloseEvent, QIcon
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QMenu,
    QPlainTextEdit,
    QSystemTrayIcon,
)


def resource_path(filename: str) -> str:
    base_path = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return str(base_path / filename)


class StickyNoteWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Zen Notes")
        self.resize(380, 320)

        self.notes_path = Path.home() / ".local" / "share" / "zen-notes" / "notes.txt"

        self.editor = QPlainTextEdit()
        self.editor.setStyleSheet("""
            QPlainTextEdit {
                background-color: #FFF59D;
                color: black;
                border: none;
                padding: 8px;
                font-size: 21px;
            }
        """)
        self.setCentralWidget(self.editor)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #FFF59D;
            }
        """)

        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(QIcon(resource_path("sticky.png")))

        tray_menu = QMenu()

        show_action = QAction("Show", self)
        show_action.triggered.connect(self.show_and_raise)
        tray_menu.addAction(show_action)

        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.exit_app)
        tray_menu.addAction(exit_action)

        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.on_tray_activated)
        self.tray_icon.show()

        self.save_timer = QTimer(self)
        self.save_timer.setSingleShot(True)
        self.save_timer.timeout.connect(self.save_note)

        self.editor.textChanged.connect(self.schedule_save)

        self.load_note()

    def load_note(self):
        if self.notes_path.exists():
            try:
                self.editor.setPlainText(self.notes_path.read_text(encoding="utf-8"))
            except Exception as e:
                print(f"Failed to load note: {e}")

    def save_note(self):
        try:
            self.notes_path.parent.mkdir(parents=True, exist_ok=True)
            self.notes_path.write_text(self.editor.toPlainText(), encoding="utf-8")
        except Exception as e:
            print(f"Failed to save note: {e}")

    def schedule_save(self):
        self.save_timer.start(400)

    def showEvent(self, event):
        super().showEvent(event)

        screen = QApplication.primaryScreen().availableGeometry()

        x = screen.width() - self.frameGeometry().width()
        y = 0

        self.move(x, y)

    def closeEvent(self, event: QCloseEvent):
        self.save_note()
        self.hide()
        event.ignore()

    def show_and_raise(self):
        self.show()
        self.raise_()
        self.activateWindow()

    def on_tray_activated(self, reason):
        if reason in (
            QSystemTrayIcon.Trigger,
            QSystemTrayIcon.DoubleClick,
        ):
            self.show_and_raise()

    def exit_app(self):
        self.save_note()
        self.tray_icon.hide()
        QApplication.quit()


def main():
    app = QApplication(sys.argv)
    window = StickyNoteWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()