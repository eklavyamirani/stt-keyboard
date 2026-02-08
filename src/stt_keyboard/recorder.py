import logging
import tempfile
import threading
import wave

import numpy as np
import sounddevice as sd
from PyQt6.QtCore import QObject, pyqtSignal

log = logging.getLogger(__name__)

WHISPER_SAMPLE_RATE = 16000


def _resample(audio: np.ndarray, orig_rate: int, target_rate: int) -> np.ndarray:
    """Simple linear interpolation resample."""
    if orig_rate == target_rate:
        return audio
    ratio = target_rate / orig_rate
    n_samples = int(len(audio) * ratio)
    indices = np.arange(n_samples) / ratio
    indices = np.clip(indices, 0, len(audio) - 1)
    left = np.floor(indices).astype(int)
    right = np.clip(left + 1, 0, len(audio) - 1)
    frac = indices - left
    return (audio[left] * (1 - frac) + audio[right] * frac).astype(np.int16)


class AudioRecorder(QObject):
    """Records audio from the microphone and saves to a temporary WAV file."""

    level_changed = pyqtSignal(float)  # 0.0–1.0 audio level for UI feedback
    recording_finished = pyqtSignal(str, float)  # (filepath, duration_seconds)
    error_occurred = pyqtSignal(str)

    def __init__(self, channels: int = 1, device=None):
        super().__init__()
        self._channels = channels
        self._device = device
        self._device_rate: int = 0
        self._frames: list[np.ndarray] = []
        self._stream: sd.InputStream | None = None
        self._lock = threading.Lock()
        self._is_recording = False

    @property
    def is_recording(self) -> bool:
        return self._is_recording

    def set_device(self, device) -> None:
        self._device = device

    def _get_device_rate(self) -> int:
        """Get native sample rate for the selected device."""
        try:
            info = sd.query_devices(self._device, "input")
            return int(info["default_samplerate"])
        except Exception:
            return 48000

    def start(self) -> None:
        if self._is_recording:
            return
        self._frames = []
        self._is_recording = True
        self._device_rate = self._get_device_rate()
        log.info("Recording at %dHz from device=%s", self._device_rate, self._device)
        try:
            self._stream = sd.InputStream(
                samplerate=self._device_rate,
                channels=self._channels,
                dtype="int16",
                device=self._device,
                callback=self._audio_callback,
            )
            self._stream.start()
        except Exception as e:
            self._is_recording = False
            self.error_occurred.emit(f"Could not start recording: {e}")

    def stop(self) -> None:
        if not self._is_recording:
            return
        self._is_recording = False
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None

        with self._lock:
            if not self._frames:
                self.error_occurred.emit("No audio captured.")
                return
            audio_data = np.concatenate(self._frames)

        duration = len(audio_data) / self._device_rate
        rms = np.sqrt(np.mean(audio_data.astype(np.float32) ** 2))
        log.info("Recorded %.1fs, RMS=%.1f, max=%d", duration, rms, np.max(np.abs(audio_data)))
        if duration < 0.3:
            self.error_occurred.emit("Recording too short.")
            return

        # Resample to 16kHz for Whisper
        audio_16k = _resample(audio_data, self._device_rate, WHISPER_SAMPLE_RATE)

        # Save to temp WAV
        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        with wave.open(tmp.name, "wb") as wf:
            wf.setnchannels(self._channels)
            wf.setsampwidth(2)  # 16-bit
            wf.setframerate(WHISPER_SAMPLE_RATE)
            wf.writeframes(audio_16k.tobytes())

        self.recording_finished.emit(tmp.name, duration)

    def _audio_callback(self, indata: np.ndarray, frames: int, time_info, status) -> None:
        if status:
            log.debug("Audio callback status: %s", status)
        data = indata.copy()
        with self._lock:
            self._frames.append(data.flatten())

        # Emit audio level (RMS normalized to 0–1)
        rms = np.sqrt(np.mean(data.astype(np.float32) ** 2)) / 32768.0
        level = min(1.0, rms * 5.0)  # amplify for visibility
        self.level_changed.emit(level)
