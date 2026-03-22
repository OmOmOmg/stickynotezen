import sys
from PySide6.QtGui import QAction, QCloseEvent, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QMenu,
    QPlainTextEdit,
    QSystemTrayIcon,
)


class StickyNoteWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Zen Notes")
        self.resize(380, 320)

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
        self.tray_icon.setIcon(QIcon("sticky.png"))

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

    def showEvent(self, event):
        super().showEvent(event)

        screen = QApplication.primaryScreen().availableGeometry()

        x = screen.width() - self.frameGeometry().width()
        y = 0

        self.move(x, y)

    def closeEvent(self, event: QCloseEvent):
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
        self.tray_icon.hide()
        QApplication.quit()


app = QApplication(sys.argv)
window = StickyNoteWindow()
window.show()
sys.exit(app.exec())