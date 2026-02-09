# Product Requirements Document: Easy Installation (pipx)

## 1. Overview

**Feature Name:** pipx Installation  
**Version:** 1.1  
**Parent Product:** STT Keyboard  

### 1.1 Summary

Provide a simple installation method using pipx that allows users to install STT Keyboard without sudo (except for the portaudio system dependency). This enables app launcher integration and easy updates without managing virtual environments manually.

### 1.2 Goals

- Simplify installation to a single `./install.sh` command
- Enable application launcher and menu integration via user-local `.desktop` file
- Allow autostart configuration through standard KDE/GNOME mechanisms
- No sudo required for the application itself (only for portaudio)

### 1.3 Non-Goals

- System-wide installation
- AUR or other package manager distribution
- Flatpak or Snap packaging

---

## 2. User Stories

| ID | Story | Priority |
|----|-------|----------|
| US-1 | As a user, I want to run `./install.sh` to install stt-keyboard without managing virtual environments. | P0 |
| US-2 | As a user, I want stt-keyboard to appear in my application launcher so that I can start it without a terminal. | P0 |
| US-3 | As a user, I want to configure stt-keyboard to autostart on login using standard system settings. | P1 |
| US-4 | As a user, I want to update with `pipx upgrade stt-keyboard`. | P1 |
| US-5 | As a user, I want to uninstall cleanly with `pipx uninstall stt-keyboard`. | P1 |

---

## 3. Functional Requirements

### 3.1 Install Script

| ID | Requirement | Details |
|----|-------------|---------|
| FR-1 | Check dependencies | Verify pipx and portaudio are available |
| FR-2 | Install pipx if missing | Use `pip install --user pipx` |
| FR-3 | Install app | Run `pipx install .` from repo directory |
| FR-4 | Install desktop file | Copy to `~/.local/share/applications/` |
| FR-5 | Handle upgrades | Detect existing install and upgrade |

### 3.2 Desktop File

| ID | Requirement | Details |
|----|-------------|---------|
| FR-6 | Exec path | `stt-keyboard` (relies on ~/.local/bin in PATH) |
| FR-7 | Icon | `audio-input-microphone` (system icon) |
| FR-8 | Categories | `Utility;Audio;Accessibility;` |
| FR-9 | Terminal | `false` (no terminal window) |

### 3.3 Installation Result

After installation:

```
~/.local/bin/stt-keyboard                           # Entry point
~/.local/pipx/venvs/stt-keyboard/                   # Isolated venv
~/.local/share/applications/stt-keyboard.desktop    # Desktop entry
```

---

## 4. Non-Functional Requirements

| ID | Requirement | Details |
|----|-------------|---------|
| NFR-1 | No sudo | App installation requires no root access |
| NFR-2 | Idempotent | Running install.sh multiple times is safe |
| NFR-3 | Clean uninstall | `pipx uninstall` + rm desktop file removes all traces |

---

## 5. Testing Plan

| Test | Expected Result |
|------|-----------------|
| Run `./install.sh` on fresh system | Installs successfully |
| Run `./install.sh` again | Upgrades without error |
| Launch from application menu | App starts, tray icon appears |
| `stt-keyboard` command | App starts from terminal |
| `pipx uninstall stt-keyboard` | Clean removal |

---

## 6. Success Metrics

| Metric | Target |
|--------|--------|
| Installation success rate | 100% on Arch with portaudio |
| Time from clone to usable app | < 2 minutes |
