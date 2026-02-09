#!/bin/bash
# Install script for stt-keyboard using pipx
# No sudo required - installs to user directories

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== STT Keyboard Installer ===${NC}"
echo

# Check if running inside a virtual environment
if [[ -n "$VIRTUAL_ENV" ]]; then
    echo -e "${RED}Error: You are inside a virtual environment.${NC}"
    echo -e "Please deactivate it first: ${YELLOW}deactivate${NC}"
    echo "Then run this script again."
    exit 1
fi

# Check for pipx
if ! command -v pipx &> /dev/null; then
    echo -e "${YELLOW}pipx not found. Attempting to install...${NC}"
    
    # Check if pip is available
    if ! /usr/bin/python -m pip --version &> /dev/null; then
        echo -e "${RED}Error: pip is not installed.${NC}"
        echo -e "Please install it first: ${YELLOW}sudo pacman -S python-pip python-pipx${NC}"
        echo "Then run this script again."
        exit 1
    fi
    
    # Use system python explicitly
    /usr/bin/python -m pip install --user pipx
    /usr/bin/python -m pipx ensurepath
    echo -e "${YELLOW}Please restart your shell or run: source ~/.bashrc${NC}"
    echo -e "${YELLOW}Then run this script again.${NC}"
    exit 1
fi

# Check for portaudio (required system dependency)
if ! pkg-config --exists portaudio-2.0 2>/dev/null; then
    echo -e "${RED}Error: portaudio is required but not installed.${NC}"
    echo -e "Please install it first: ${YELLOW}sudo pacman -S portaudio${NC}"
    exit 1
fi

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Install with pipx
echo -e "${GREEN}Installing stt-keyboard with pipx...${NC}"
if pipx list | grep -q "stt-keyboard"; then
    echo "Upgrading existing installation..."
    pipx upgrade stt-keyboard --include-injected || pipx reinstall stt-keyboard
else
    pipx install "$SCRIPT_DIR"
fi

# Install desktop file to user's applications directory
DESKTOP_DIR="$HOME/.local/share/applications"
mkdir -p "$DESKTOP_DIR"

echo -e "${GREEN}Installing desktop file...${NC}"
# Copy and update Exec path to use absolute path (Plasma may not have ~/.local/bin in PATH)
sed "s|^Exec=.*|Exec=$HOME/.local/bin/stt-keyboard|" "$SCRIPT_DIR/stt-keyboard.desktop" > "$DESKTOP_DIR/stt-keyboard.desktop"

# Update desktop database if available
if command -v update-desktop-database &> /dev/null; then
    update-desktop-database "$DESKTOP_DIR" 2>/dev/null || true
fi

echo
echo -e "${GREEN}=== Installation complete! ===${NC}"
echo
echo "You can now:"
echo "  1. Search for 'STT Keyboard' in your application launcher"
echo "  2. Run 'stt-keyboard' from the terminal"
echo
echo "To enable autostart, copy the desktop file:"
echo "  cp ~/.local/share/applications/stt-keyboard.desktop ~/.config/autostart/"
echo
echo "To uninstall:"
echo "  pipx uninstall stt-keyboard"
echo "  rm ~/.local/share/applications/stt-keyboard.desktop"
