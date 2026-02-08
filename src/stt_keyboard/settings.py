import json
import logging

import sounddevice as sd
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QVBoxLayout,
)

from stt_keyboard.constants import AVAILABLE_MODELS, CONFIG_FILE, DEFAULT_LANGUAGE, DEFAULT_MODEL_SIZE

log = logging.getLogger(__name__)

LANGUAGES = [
    ("Auto-detect", "auto"),
    ("English", "en"),
    ("Spanish", "es"),
    ("French", "fr"),
    ("German", "de"),
    ("Italian", "it"),
    ("Portuguese", "pt"),
    ("Dutch", "nl"),
    ("Russian", "ru"),
    ("Chinese", "zh"),
    ("Japanese", "ja"),
    ("Korean", "ko"),
    ("Arabic", "ar"),
    ("Hindi", "hi"),
    ("Turkish", "tr"),
    ("Polish", "pl"),
    ("Ukrainian", "uk"),
    ("Czech", "cs"),
    ("Swedish", "sv"),
    ("Danish", "da"),
]


class SettingsManager:
    """Read/write application settings."""

    def __init__(self):
        self._data: dict = {}
        self._load()

    def _load(self) -> None:
        if CONFIG_FILE.exists():
            try:
                self._data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                self._data = {}

    def _save(self) -> None:
        tmp = CONFIG_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(self._data, indent=2), encoding="utf-8")
        tmp.replace(CONFIG_FILE)

    @property
    def model_size(self) -> str:
        return self._data.get("model_size", DEFAULT_MODEL_SIZE)

    @model_size.setter
    def model_size(self, value: str) -> None:
        self._data["model_size"] = value
        self._save()

    @property
    def language(self) -> str:
        return self._data.get("language", DEFAULT_LANGUAGE)

    @language.setter
    def language(self, value: str) -> None:
        self._data["language"] = value
        self._save()

    @property
    def audio_device(self):
        return self._data.get("audio_device", None)

    @audio_device.setter
    def audio_device(self, value) -> None:
        self._data["audio_device"] = value
        self._save()


class SettingsDialog(QDialog):
    """Settings dialog for model, language, and audio device."""

    def __init__(self, settings: SettingsManager, parent=None):
        super().__init__(parent)
        self.setWindowTitle("STT Keyboard — Settings")
        self.setMinimumWidth(400)
        self._settings = settings

        layout = QVBoxLayout(self)
        form = QFormLayout()

        # Model size
        self._model_combo = QComboBox()
        self._model_combo.addItems(AVAILABLE_MODELS)
        self._model_combo.setCurrentText(settings.model_size)
        form.addRow("Model Size:", self._model_combo)

        self._model_warning = QLabel("⚠️ large-v3 is slow on CPU. Consider 'base' or 'small'.")
        self._model_warning.setStyleSheet("color: #c0a000; font-size: 11px;")
        self._model_warning.setWordWrap(True)
        self._update_model_warning(settings.model_size)
        self._model_combo.currentTextChanged.connect(self._update_model_warning)
        form.addRow("", self._model_warning)

        # Language
        self._lang_combo = QComboBox()
        for display, code in LANGUAGES:
            self._lang_combo.addItem(display, code)
        idx = next((i for i, (_, c) in enumerate(LANGUAGES) if c == settings.language), 0)
        self._lang_combo.setCurrentIndex(idx)
        form.addRow("Language:", self._lang_combo)

        # Audio device
        self._device_combo = QComboBox()
        self._device_combo.addItem("Default", None)
        try:
            devices = sd.query_devices()
            for i, d in enumerate(devices):
                if d["max_input_channels"] > 0:
                    self._device_combo.addItem(f"{d['name']}", i)
        except Exception:
            pass
        if settings.audio_device is not None:
            idx = self._device_combo.findData(settings.audio_device)
            if idx >= 0:
                self._device_combo.setCurrentIndex(idx)
        form.addRow("Audio Device:", self._device_combo)

        layout.addLayout(form)

        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _update_model_warning(self, model: str) -> None:
        self._model_warning.setVisible(model in ("medium", "large-v3"))

    def _save(self) -> None:
        self._settings.model_size = self._model_combo.currentText()
        self._settings.language = self._lang_combo.currentData()
        self._settings.audio_device = self._device_combo.currentData()
        self.accept()
