import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from stt_keyboard.clipboard import copy_to_clipboard
from stt_keyboard.constants import HISTORY_FILE


class HistoryManager:
    """Read/write transcription history to a JSON file."""

    def __init__(self, path: Path = HISTORY_FILE):
        self._path = path
        self._entries: list[dict] = []
        self._load()

    def _load(self) -> None:
        if self._path.exists():
            try:
                self._entries = json.loads(self._path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                self._entries = []

    def _save(self) -> None:
        tmp = self._path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self._entries, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self._path)

    @property
    def entries(self) -> list[dict]:
        return list(self._entries)

    def add(self, text: str, duration_seconds: float) -> dict:
        entry = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "text": text,
            "duration_seconds": round(duration_seconds, 1),
        }
        self._entries.insert(0, entry)
        self._save()
        return entry

    def delete(self, entry_id: str) -> None:
        self._entries = [e for e in self._entries if e["id"] != entry_id]
        self._save()

    def clear(self) -> None:
        self._entries = []
        self._save()

    def search(self, query: str) -> list[dict]:
        q = query.lower()
        return [e for e in self._entries if q in e["text"].lower()]


class HistoryEntryWidget(QWidget):
    """A single history entry row."""

    deleted = pyqtSignal(str)  # entry id

    def __init__(self, entry: dict, parent=None):
        super().__init__(parent)
        self._entry = entry

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 6)

        # Header row: timestamp + duration + buttons
        header = QHBoxLayout()
        ts = datetime.fromisoformat(entry["timestamp"]).astimezone()
        time_label = QLabel(ts.strftime("%Y-%m-%d %I:%M %p"))
        time_label.setStyleSheet("color: #888; font-size: 11px;")
        dur_label = QLabel(f"({entry['duration_seconds']}s)")
        dur_label.setStyleSheet("color: #888; font-size: 11px;")

        copy_btn = QPushButton("📋 Copy")
        copy_btn.setFixedWidth(80)
        copy_btn.clicked.connect(lambda: copy_to_clipboard(entry["text"]))

        del_btn = QPushButton("🗑")
        del_btn.setFixedWidth(32)
        del_btn.clicked.connect(lambda: self.deleted.emit(entry["id"]))

        header.addWidget(time_label)
        header.addWidget(dur_label)
        header.addStretch()
        header.addWidget(copy_btn)
        header.addWidget(del_btn)
        layout.addLayout(header)

        # Text
        text_label = QLabel(entry["text"])
        text_label.setWordWrap(True)
        text_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(text_label)

        self.setStyleSheet("HistoryEntryWidget { border-bottom: 1px solid #ddd; }")


class HistoryWindow(QWidget):
    """Window displaying transcription history."""

    def __init__(self, history_manager: HistoryManager, parent=None):
        super().__init__(parent)
        self._history = history_manager
        self.setWindowTitle("STT Keyboard — History")
        self.setMinimumSize(550, 400)
        self.resize(600, 500)

        main_layout = QVBoxLayout(self)

        # Search bar
        self._search = QLineEdit()
        self._search.setPlaceholderText("Search transcriptions...")
        self._search.textChanged.connect(self._refresh)
        main_layout.addWidget(self._search)

        # Scroll area for entries
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._container = QWidget()
        self._entries_layout = QVBoxLayout(self._container)
        self._entries_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self._scroll.setWidget(self._container)
        main_layout.addWidget(self._scroll)

        # Clear all button
        clear_btn = QPushButton("Clear All History")
        clear_btn.clicked.connect(self._clear_all)
        main_layout.addWidget(clear_btn)

        self._refresh()

    def _refresh(self) -> None:
        # Remove existing widgets
        while self._entries_layout.count():
            item = self._entries_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        query = self._search.text().strip()
        entries = self._history.search(query) if query else self._history.entries
        for entry in entries:
            widget = HistoryEntryWidget(entry)
            widget.deleted.connect(self._delete_entry)
            self._entries_layout.addWidget(widget)

        if not entries:
            empty = QLabel("No transcriptions found." if query else "No history yet.")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet("color: #888; padding: 40px;")
            self._entries_layout.addWidget(empty)

    def _delete_entry(self, entry_id: str) -> None:
        self._history.delete(entry_id)
        self._refresh()

    def _clear_all(self) -> None:
        if not self._history.entries:
            return
        reply = QMessageBox.question(
            self,
            "Clear History",
            "Delete all transcription history?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self._history.clear()
            self._refresh()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._refresh()
