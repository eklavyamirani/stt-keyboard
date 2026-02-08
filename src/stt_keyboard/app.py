import logging
import sys

from PyQt6.QtWidgets import QApplication

from stt_keyboard.constants import APP_DISPLAY_NAME

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s: %(message)s",
)


def run() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(APP_DISPLAY_NAME)
    app.setQuitOnLastWindowClosed(False)  # Keep running with just tray icon

    from stt_keyboard.tray import TrayApp

    _tray = TrayApp()  # noqa: F841 — prevent GC

    return app.exec()
