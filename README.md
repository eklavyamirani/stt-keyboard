# STT Keyboard

Local speech-to-text transcription app for Arch Linux / KDE Plasma. Click a system tray icon to record speech, transcribe it locally with [faster-whisper](https://github.com/SYSTRAN/faster-whisper), and automatically copy the result to your clipboard.

## Features

- **System tray integration** — left-click to start/stop recording, right-click for menu
- **Local & private** — all processing happens on-device using faster-whisper (no cloud)
- **Auto clipboard** — transcribed text is automatically copied to clipboard
- **Desktop notifications** — get notified when transcription is complete
- **History** — searchable history of all past transcriptions with one-click copy
- **Configurable** — choose model size, language, and audio device

## Requirements

- Arch Linux with KDE Plasma
- Python 3.10+
- PortAudio (`sudo pacman -S portaudio`)
- wl-clipboard (`sudo pacman -S wl-clipboard`) — for clipboard support on Wayland
- A microphone

## Installation

### Quick Install (Recommended)

Requires `pipx` and `portaudio`. No sudo needed for the app itself.

```bash
# Install system dependencies
sudo pacman -S portaudio wl-clipboard

# Clone and run install script
git clone https://github.com/eklavyamirani/stt-keyboard.git
cd stt-keyboard
./install.sh
```

This installs stt-keyboard to `~/.local/bin/` and adds a desktop entry to your application launcher.

### Using pipx directly

```bash
# Install portaudio first
sudo pacman -S portaudio

# Install with pipx from GitHub
pipx install git+https://github.com/eklavyamirani/stt-keyboard.git

# Copy desktop file for app launcher integration
curl -o ~/.local/share/applications/stt-keyboard.desktop \
  https://raw.githubusercontent.com/eklavyamirani/stt-keyboard/master/stt-keyboard.desktop
```

### Development install

```bash
git clone https://github.com/eklavyamirani/stt-keyboard.git
cd stt-keyboard
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Usage

After installation, search for "STT Keyboard" in your application launcher, or run from terminal:

```bash
stt-keyboard
```

The app starts in the system tray:

1. **Left-click** the tray icon to start recording
2. **Left-click** again to stop — transcription begins automatically
3. The transcribed text is copied to your clipboard and a notification appears
4. **Right-click** the tray icon for:
   - **History** — view, search, and re-copy past transcriptions
   - **Settings** — change model size, language, audio device
   - **Quit** — exit the application

### First Run

On first launch, the app downloads the Whisper model (~3GB for `large-v3`). This is a one-time download. You can switch to a smaller model (e.g., `base`, `small`) in Settings for faster performance.

## Configuration

Settings are stored in `~/.config/stt-keyboard/config.json`:

| Setting | Default | Description |
|---------|---------|-------------|
| `model_size` | `large-v3` | Whisper model size: `tiny`, `base`, `small`, `medium`, `large-v3` |
| `language` | `auto` | Transcription language or `auto` for auto-detection |
| `audio_device` | `null` | Audio input device (null = system default) |

Transcription history is saved to `~/.local/share/stt-keyboard/history.json`.

## Autostart

To start STT Keyboard automatically on login:

1. Open System Settings → Autostart
2. Click "Add Application"
3. Search for "STT Keyboard" and add it

Or manually:
```bash
cp ~/.local/share/applications/stt-keyboard.desktop ~/.config/autostart/
```

## Uninstall

```bash
pipx uninstall stt-keyboard
rm ~/.local/share/applications/stt-keyboard.desktop
rm ~/.config/autostart/stt-keyboard.desktop 2>/dev/null
```

## License

MIT
