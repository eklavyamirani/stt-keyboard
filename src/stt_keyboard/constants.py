import os
from pathlib import Path

APP_NAME = "stt-keyboard"
APP_DISPLAY_NAME = "STT Keyboard"

# XDG directories
DATA_DIR = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")) / APP_NAME
CONFIG_DIR = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / APP_NAME

HISTORY_FILE = DATA_DIR / "history.json"
CONFIG_FILE = CONFIG_DIR / "config.json"

# Audio settings
SAMPLE_RATE = 16000
CHANNELS = 1
DTYPE = "int16"

# Whisper defaults
DEFAULT_MODEL_SIZE = "large-v3"
DEFAULT_LANGUAGE = "auto"
AVAILABLE_MODELS = ["tiny", "base", "small", "medium", "large-v3"]

# Ensure directories exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
CONFIG_DIR.mkdir(parents=True, exist_ok=True)
