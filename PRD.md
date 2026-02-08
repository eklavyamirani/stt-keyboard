# Product Requirements Document: STT Keyboard

## 1. Overview

**Product Name:** STT Keyboard
**Version:** 1.0
**Platform:** Arch Linux with KDE Plasma desktop
**Target Device:** Microsoft Surface Pro 7 (Intel CPU, no discrete GPU)

### 1.1 Summary

STT Keyboard is a local speech-to-text application that lives in the KDE Plasma system tray. Users click the tray icon to start recording speech, which is transcribed locally using the Whisper model and automatically copied to the clipboard. A history window provides access to all past transcriptions for review and re-use.

### 1.2 Goals

- Provide fast, private, fully offline speech-to-text transcription
- Integrate seamlessly with the KDE Plasma desktop via system tray
- Minimize friction: one click to record, automatic clipboard copy
- Maintain a searchable history of all transcriptions

### 1.3 Non-Goals

- Real-time streaming transcription (transcription happens after recording stops)
- Cloud-based transcription services
- Multi-user support
- Mobile or web platform support
- Speaker diarization (identifying who is speaking)

---

## 2. User Personas

### Primary User
A power user running Arch Linux with KDE Plasma on a Surface Pro 7 who frequently needs to dictate text rather than type. Values privacy (local-only processing), efficiency (minimal clicks), and the ability to review past transcriptions.

---

## 3. User Stories

| ID | Story | Priority |
|----|-------|----------|
| US-1 | As a user, I want to click a system tray icon to start recording my voice so that I can dictate text hands-free. | P0 |
| US-2 | As a user, I want to click the icon again to stop recording so that the transcription process begins. | P0 |
| US-3 | As a user, I want the transcribed text automatically copied to my clipboard so that I can immediately paste it anywhere. | P0 |
| US-4 | As a user, I want a desktop notification when transcription is complete so that I know the text is ready to paste. | P0 |
| US-5 | As a user, I want to access a history of all my transcriptions so that I can re-copy text I previously dictated. | P0 |
| US-6 | As a user, I want to search and filter my transcription history so that I can quickly find specific text. | P1 |
| US-7 | As a user, I want to delete individual history entries or clear all history so that I can manage my data. | P1 |
| US-8 | As a user, I want to configure the Whisper model size so that I can balance accuracy vs. speed for my hardware. | P1 |
| US-9 | As a user, I want to select which audio input device to use so that I can choose between built-in and external microphones. | P1 |
| US-10 | As a user, I want to set the transcription language so that it accurately transcribes my speech. | P2 |
| US-11 | As a user, I want visual feedback on the tray icon so that I can see whether the app is idle, recording, or processing. | P0 |

---

## 4. Functional Requirements

### 4.1 System Tray Integration

| ID | Requirement | Details |
|----|-------------|---------|
| FR-1 | System tray icon | The application must display a persistent icon in the KDE Plasma system tray. |
| FR-2 | Left-click toggle | Left-clicking the tray icon toggles between recording and idle states. |
| FR-3 | Right-click menu | Right-clicking opens a context menu with: History, Settings, Quit. |
| FR-4 | State icons | The tray icon must visually change to reflect three states: **idle** (default), **recording** (active capture), **processing** (transcribing). |
| FR-5 | Tooltip | The tray icon tooltip shows the current state (e.g., "Ready", "Recording...", "Transcribing..."). |

### 4.2 Audio Recording

| ID | Requirement | Details |
|----|-------------|---------|
| FR-6 | Push-to-talk | Recording starts on first click and stops on second click (push-to-talk model). |
| FR-7 | Audio format | Audio is captured at 16kHz, mono, 16-bit PCM (Whisper's native format). |
| FR-8 | Device selection | The user can select the audio input device in settings. Defaults to system default. |
| FR-9 | Temp storage | Recorded audio is saved to a temporary WAV file, deleted after transcription. |

### 4.3 Transcription

| ID | Requirement | Details |
|----|-------------|---------|
| FR-10 | Local inference | All transcription is performed locally using faster-whisper (CTranslate2 backend). No data leaves the device. |
| FR-11 | Model selection | Users can select the Whisper model size: `tiny`, `base`, `small`, `medium`, `large-v3`. Default: `large-v3`. |
| FR-12 | CPU inference | The application runs inference on CPU (Intel, no CUDA). |
| FR-13 | Background processing | Transcription runs in a background thread; the UI remains responsive. |
| FR-14 | Model download | On first run (or model change), the application downloads the selected model with a progress indicator. |
| FR-15 | Language config | Users can set the transcription language or leave it on auto-detect. |

### 4.4 Clipboard

| ID | Requirement | Details |
|----|-------------|---------|
| FR-16 | Auto-copy | Transcribed text is automatically copied to the system clipboard upon completion. |
| FR-17 | Notification | A desktop notification confirms the text was copied, showing a preview of the transcribed text. |

### 4.5 History

| ID | Requirement | Details |
|----|-------------|---------|
| FR-18 | Persistent history | All transcriptions are saved to a JSON file at `~/.local/share/stt-keyboard/history.json`. |
| FR-19 | History entries | Each entry stores: timestamp (ISO 8601), transcribed text, audio duration (seconds). |
| FR-20 | History window | A dedicated window displays all past transcriptions in a scrollable list, sorted newest first. |
| FR-21 | Copy from history | Each history entry has a "Copy" button that copies the text to clipboard. |
| FR-22 | Delete entries | Users can delete individual entries or clear all history. |
| FR-23 | Search | A search bar filters history entries by text content. |

### 4.6 Settings

| ID | Requirement | Details |
|----|-------------|---------|
| FR-24 | Settings dialog | A settings window accessible from the tray menu. |
| FR-25 | Configurable options | Model size, transcription language, audio input device. |
| FR-26 | Settings persistence | Settings are stored in `~/.config/stt-keyboard/config.json`. |
| FR-27 | Live apply | Settings changes (e.g., language, device) apply without restarting the app. Model changes require a reload. |

---

## 5. Non-Functional Requirements

| ID | Requirement | Details |
|----|-------------|---------|
| NFR-1 | Privacy | All processing is local. No network requests except for initial model download. |
| NFR-2 | Startup time | The application should start and show the tray icon within 2 seconds (model loading happens lazily or in background). |
| NFR-3 | Responsiveness | The UI must remain responsive during recording and transcription (all heavy work in background threads). |
| NFR-4 | Memory usage | Idle memory usage should be under 100MB. During transcription with large-v3, peak usage may reach ~3GB. |
| NFR-5 | Reliability | The application should handle audio device disconnection, empty recordings, and model loading failures gracefully with user-facing error messages. |
| NFR-6 | Compatibility | Must work on Arch Linux with KDE Plasma 5.x/6.x, Python 3.10+. |
| NFR-7 | Data safety | History file writes are atomic (write to temp file, then rename) to prevent corruption. |

---

## 6. UI/UX Specification

### 6.1 System Tray States

| State | Icon | Tooltip | Behavior |
|-------|------|---------|----------|
| Idle | Microphone (gray) | "STT Keyboard — Ready" | Left-click starts recording |
| Recording | Microphone (red, pulsing) | "STT Keyboard — Recording..." | Left-click stops recording, begins transcription |
| Processing | Microphone (amber, spinner) | "STT Keyboard — Transcribing..." | Left-click disabled; processing in progress |
| Loading | Microphone (dim) | "STT Keyboard — Loading model..." | Shown during initial model load |

### 6.2 Context Menu (Right-Click)

```
┌──────────────────┐
│ 📋 History       │
│ ⚙️  Settings      │
│ ─────────────── │
│ ❌ Quit           │
└──────────────────┘
```

### 6.3 History Window

```
┌─────────────────────────────────────────────────────┐
│ STT Keyboard — History                    [_][□][✕] │
├─────────────────────────────────────────────────────┤
│ 🔍 [Search transcriptions...              ]        │
├─────────────────────────────────────────────────────┤
│ ┌─────────────────────────────────────────────────┐ │
│ │ 2026-02-08 10:32 AM  (12s)           [📋 Copy] │ │
│ │ "Please send the quarterly report to the team"  │ │
│ ├─────────────────────────────────────────────────┤ │
│ │ 2026-02-08 10:28 AM  (5s)            [📋 Copy] │ │
│ │ "Meeting at 3 PM tomorrow"                      │ │
│ ├─────────────────────────────────────────────────┤ │
│ │ 2026-02-08 09:15 AM  (8s)            [📋 Copy] │ │
│ │ "Remember to update the documentation before..." │ │
│ └─────────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────┤
│ [Clear All History]                                 │
└─────────────────────────────────────────────────────┘
```

### 6.4 Settings Window

```
┌─────────────────────────────────────────────────────┐
│ STT Keyboard — Settings                   [_][□][✕] │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Model Size:    [ large-v3           ▾]             │
│                 ⚠️ large-v3 is slow on CPU.          │
│                   Consider 'base' or 'small'.       │
│                                                     │
│  Language:      [ Auto-detect        ▾]             │
│                                                     │
│  Audio Device:  [ Default            ▾]             │
│                                                     │
├─────────────────────────────────────────────────────┤
│                              [Cancel]  [Save]       │
└─────────────────────────────────────────────────────┘
```

---

## 7. Technical Architecture

### 7.1 Component Diagram

```
┌─────────────────────────────────────────────┐
│              System Tray Icon               │
│  (Left-click: toggle recording)             │
│  (Right-click: menu → History / Settings)   │
└─────────┬───────────────────────────────────┘
          │
          ▼
┌─────────────────────┐    ┌──────────────────┐
│  Audio Recorder     │───▶│  Transcriber     │
│  (sounddevice)      │    │  (faster-whisper) │
│  Runs in QThread    │    │  Runs in QThread  │
└─────────────────────┘    └────────┬─────────┘
                                    │
                           ┌────────▼─────────┐
                           │  Result Handler   │
                           │  • Copy to clip   │
                           │  • Save to history│
                           │  • Show notif     │
                           └──────────────────┘
```

### 7.2 Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.10+ |
| GUI Framework | PyQt6 |
| Speech-to-Text | faster-whisper (CTranslate2) |
| Audio Capture | sounddevice (PortAudio) |
| Clipboard | PyQt6 QClipboard |
| Storage | JSON files |
| Packaging | pyproject.toml, optional PKGBUILD |

### 7.3 File Structure

```
stt-keyboard/
├── pyproject.toml
├── README.md
├── PRD.md
├── src/
│   └── stt_keyboard/
│       ├── __init__.py
│       ├── __main__.py          # Entry point
│       ├── app.py               # QApplication setup, orchestration
│       ├── tray.py              # System tray icon & menu
│       ├── recorder.py          # Audio recording (sounddevice)
│       ├── transcriber.py       # Whisper transcription wrapper
│       ├── clipboard.py         # Clipboard operations
│       ├── history.py           # History manager & history window
│       ├── settings.py          # Settings dialog & persistence
│       ├── constants.py         # Paths, defaults, config keys
│       └── resources/
│           ├── icon-idle.svg
│           ├── icon-recording.svg
│           └── icon-processing.svg
```

### 7.4 Data Formats

**History entry (`history.json`):**
```json
[
  {
    "id": "uuid-v4",
    "timestamp": "2026-02-08T10:32:15Z",
    "text": "Please send the quarterly report to the team",
    "duration_seconds": 12.3
  }
]
```

**Settings (`config.json`):**
```json
{
  "model_size": "large-v3",
  "language": "auto",
  "audio_device": null
}
```

---

## 8. Edge Cases & Error Handling

| Scenario | Behavior |
|----------|----------|
| No microphone detected | Show error notification: "No microphone found. Check audio settings." |
| Empty recording (silence) | Show notification: "No speech detected." Do not add to history. |
| Model not downloaded | Show download progress dialog on first use. |
| Model download fails | Show error with retry option. |
| Disk full (can't save history) | Show warning notification; transcription still copied to clipboard. |
| Application crash during recording | Temp audio files are cleaned up on next startup. |
| Clipboard unavailable | Show notification: "Could not copy to clipboard." Text is still saved to history. |

---

## 9. Success Metrics

| Metric | Target |
|--------|--------|
| Time from click to recording start | < 500ms |
| Transcription accuracy (WER) | ≤ 11% on English speech (large-v3) |
| Time to copy result to clipboard | < 1s after transcription completes |
| Application startup to tray icon visible | < 2s |
| History search response time | < 100ms for up to 10,000 entries |

---

## 10. Future Considerations (Out of Scope for v1)

- Global keyboard shortcut to toggle recording (e.g., `Super+Shift+S`)
- Real-time streaming transcription (show partial results as user speaks)
- Auto-type: directly type transcribed text into the focused application instead of clipboard
- Multiple language support per session
- Audio playback from history (save audio alongside text)
- Export history to CSV/TXT
- Wayland-native clipboard support improvements
