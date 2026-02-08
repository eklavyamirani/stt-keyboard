import logging
from enum import Enum, auto
from pathlib import Path

from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from stt_keyboard.clipboard import copy_to_clipboard
from stt_keyboard.constants import APP_DISPLAY_NAME
from stt_keyboard.history import HistoryManager, HistoryWindow
from stt_keyboard.recorder import AudioRecorder
from stt_keyboard.settings import SettingsDialog, SettingsManager
from stt_keyboard.transcriber import Transcriber

log = logging.getLogger(__name__)

RESOURCES = Path(__file__).parent / "resources"


class AppState(Enum):
    LOADING = auto()
    IDLE = auto()
    RECORDING = auto()
    PROCESSING = auto()


class ModelLoaderThread(QThread):
    """Load the whisper model in a background thread."""

    finished = pyqtSignal()
    error = pyqtSignal(str)

    def __init__(self, transcriber: Transcriber, model_size: str):
        super().__init__()
        self._transcriber = transcriber
        self._model_size = model_size

    def run(self) -> None:
        try:
            self._transcriber.load_model(self._model_size)
            self.finished.emit()
        except Exception as e:
            log.exception("Failed to load model")
            self.error.emit(str(e))


class TrayApp:
    """Main application controller tied to the system tray icon."""

    def __init__(self):
        self._settings = SettingsManager()
        self._history = HistoryManager()
        self._transcriber = Transcriber()
        self._recorder = AudioRecorder(device=self._settings.audio_device)
        self._state = AppState.LOADING
        self._current_duration = 0.0

        self._history_window: HistoryWindow | None = None
        self._model_loader: ModelLoaderThread | None = None
        self._transcribe_worker = None

        # Icons
        self._icons = {
            AppState.LOADING: QIcon(str(RESOURCES / "icon-processing.svg")),
            AppState.IDLE: QIcon(str(RESOURCES / "icon-idle.svg")),
            AppState.RECORDING: QIcon(str(RESOURCES / "icon-recording.svg")),
            AppState.PROCESSING: QIcon(str(RESOURCES / "icon-processing.svg")),
        }

        # System tray
        self._tray = QSystemTrayIcon()
        self._tray.activated.connect(self._on_tray_activated)
        self._set_state(AppState.LOADING)
        self._build_menu()
        self._tray.show()

        # Connect recorder signals
        self._recorder.recording_finished.connect(self._on_recording_finished)
        self._recorder.error_occurred.connect(self._on_error)

        # Load model in background
        self._load_model()

    def _build_menu(self) -> None:
        menu = QMenu()
        menu.addAction("📋 History", self._show_history)
        menu.addAction("⚙️ Settings", self._show_settings)
        menu.addSeparator()
        menu.addAction("❌ Quit", QApplication.quit)
        self._tray.setContextMenu(menu)

    def _set_state(self, state: AppState) -> None:
        self._state = state
        self._tray.setIcon(self._icons[state])
        tooltips = {
            AppState.LOADING: f"{APP_DISPLAY_NAME} — Loading model...",
            AppState.IDLE: f"{APP_DISPLAY_NAME} — Ready",
            AppState.RECORDING: f"{APP_DISPLAY_NAME} — Recording...",
            AppState.PROCESSING: f"{APP_DISPLAY_NAME} — Transcribing...",
        }
        self._tray.setToolTip(tooltips[state])

    def _load_model(self) -> None:
        self._set_state(AppState.LOADING)
        self._model_loader = ModelLoaderThread(self._transcriber, self._settings.model_size)
        self._model_loader.finished.connect(self._on_model_loaded)
        self._model_loader.error.connect(self._on_model_error)
        self._model_loader.start()

    def _on_model_loaded(self) -> None:
        log.info("Model ready")
        self._set_state(AppState.IDLE)
        self._tray.showMessage(APP_DISPLAY_NAME, "Model loaded. Ready to transcribe.", QSystemTrayIcon.MessageIcon.Information, 2000)

    def _on_model_error(self, msg: str) -> None:
        log.error("Model load error: %s", msg)
        self._set_state(AppState.IDLE)
        self._tray.showMessage(APP_DISPLAY_NAME, f"Failed to load model: {msg}", QSystemTrayIcon.MessageIcon.Critical, 5000)

    def _on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason != QSystemTrayIcon.ActivationReason.Trigger:
            return
        if self._state == AppState.LOADING:
            self._tray.showMessage(APP_DISPLAY_NAME, "Model is still loading, please wait...", QSystemTrayIcon.MessageIcon.Information, 2000)
            return
        if self._state == AppState.PROCESSING:
            return
        if self._state == AppState.IDLE:
            self._start_recording()
        elif self._state == AppState.RECORDING:
            self._stop_recording()

    def _start_recording(self) -> None:
        self._recorder.set_device(self._settings.audio_device)
        self._recorder.start()
        self._set_state(AppState.RECORDING)

    def _stop_recording(self) -> None:
        self._recorder.stop()
        # State will change to PROCESSING in _on_recording_finished

    def _on_recording_finished(self, audio_path: str, duration: float) -> None:
        self._current_duration = duration
        self._set_state(AppState.PROCESSING)

        if not self._transcriber.is_loaded:
            self._on_error("Model not loaded yet.")
            return

        lang = self._settings.language
        worker = self._transcriber.transcribe(audio_path, lang if lang != "auto" else None)
        self._transcribe_worker = worker
        worker.finished.connect(self._on_transcription_done)
        worker.error.connect(self._on_error)
        worker.start()

    def _on_transcription_done(self, text: str) -> None:
        self._set_state(AppState.IDLE)
        if not text:
            self._tray.showMessage(APP_DISPLAY_NAME, "No speech detected.", QSystemTrayIcon.MessageIcon.Warning, 2000)
            return

        copy_to_clipboard(text)
        self._history.add(text, self._current_duration)

        preview = text[:80] + "..." if len(text) > 80 else text
        self._tray.showMessage(APP_DISPLAY_NAME, f"Copied: {preview}", QSystemTrayIcon.MessageIcon.Information, 3000)

    def _on_error(self, msg: str) -> None:
        self._set_state(AppState.IDLE)
        self._tray.showMessage(APP_DISPLAY_NAME, msg, QSystemTrayIcon.MessageIcon.Warning, 3000)

    def _show_history(self) -> None:
        if self._history_window is None:
            self._history_window = HistoryWindow(self._history)
        self._history_window.show()
        self._history_window.raise_()
        self._history_window.activateWindow()

    def _show_settings(self) -> None:
        old_model = self._settings.model_size
        dialog = SettingsDialog(self._settings)
        if dialog.exec() and self._settings.model_size != old_model:
            self._load_model()
