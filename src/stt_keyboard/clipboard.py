import os
import subprocess

from PyQt6.QtWidgets import QApplication


def copy_to_clipboard(text: str) -> None:
    """Copy text to the system clipboard."""
    if os.environ.get("XDG_SESSION_TYPE") == "wayland":
        try:
            subprocess.run(["wl-copy", "--", text], check=True)
            return
        except (FileNotFoundError, subprocess.CalledProcessError):
            pass
    clipboard = QApplication.clipboard()
    if clipboard is not None:
        clipboard.setText(text)
