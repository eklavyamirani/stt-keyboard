import os
import logging

from PyQt6.QtCore import QThread, pyqtSignal

log = logging.getLogger(__name__)


class TranscribeWorker(QThread):
    """Runs transcription in a background thread."""

    finished = pyqtSignal(str)  # transcribed text
    error = pyqtSignal(str)

    def __init__(self, model, audio_path: str, language: str | None = None):
        super().__init__()
        self._model = model
        self._audio_path = audio_path
        self._language = language

    def run(self) -> None:
        try:
            kwargs: dict = {
                "beam_size": 5,
                "vad_filter": True,
                "vad_parameters": {
                    "min_silence_duration_ms": 1000,
                    "speech_pad_ms": 300,
                    "threshold": 0.3,
                },
            }
            if self._language and self._language != "auto":
                kwargs["language"] = self._language

            segments, _info = self._model.transcribe(self._audio_path, **kwargs)
            text = " ".join(seg.text.strip() for seg in segments).strip()
            self.finished.emit(text)
        except Exception as e:
            log.exception("Transcription failed")
            self.error.emit(f"Transcription failed: {e}")
        finally:
            # Clean up temp audio file
            try:
                os.unlink(self._audio_path)
            except OSError:
                pass


class Transcriber:
    """Manages the faster-whisper model and transcription jobs."""

    def __init__(self):
        self._model = None
        self._model_size: str | None = None
        self._worker: TranscribeWorker | None = None

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    @property
    def is_busy(self) -> bool:
        return self._worker is not None and self._worker.isRunning()

    def load_model(self, model_size: str) -> None:
        """Load or reload the whisper model. Call from a thread if needed."""
        if self._model_size == model_size and self._model is not None:
            return
        log.info("Loading whisper model: %s", model_size)
        from faster_whisper import WhisperModel

        self._model = WhisperModel(model_size, device="cpu", compute_type="int8")
        self._model_size = model_size
        log.info("Model loaded: %s", model_size)

    def transcribe(
        self, audio_path: str, language: str | None = None
    ) -> TranscribeWorker:
        """Start transcription in a background thread. Returns the worker."""
        if self._model is None:
            raise RuntimeError("Model not loaded")
        self._worker = TranscribeWorker(self._model, audio_path, language)
        return self._worker
