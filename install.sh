#!/usr/bin/env bash
# StickTo — Linux Installer & Autostart Setup
set -euo pipefail

SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="${HOME}/.local/bin"
APPS_DIR="${HOME}/.local/share/applications"
AUTOSTART_DIR="${HOME}/.config/autostart"
ICONS_SCALABLE_DIR="${HOME}/.local/share/icons/hicolor/scalable/apps"
ICONS_PNG_DIR="${HOME}/.local/share/icons/hicolor/256x256/apps"

echo "==========================================="
echo " Installing StickTo for Linux (${USER})"
echo "==========================================="

# 1. Check Python
PYTHON_BIN="$(which python3 2>/dev/null || true)"
if [[ -z "$PYTHON_BIN" ]]; then
    echo "ERROR: python3 is not installed." >&2
    exit 1
fi
echo "✓ Python found: $PYTHON_BIN"

# 2. Check xdotool (for window pinning)
if command -v xdotool >/dev/null 2>&1; then
    echo "✓ xdotool found: $(which xdotool)"
else
    echo "⚠ WARNING: xdotool is not installed. Pin-to-window feature requires xdotool."
    echo "  You can install it later with: sudo apt install xdotool"
fi

# 3. Ensure PyQt6 is installed
echo "Checking PyQt6..."
if ! "$PYTHON_BIN" -c "import PyQt6" >/dev/null 2>&1; then
    echo "Installing PyQt6 via pip..."
    "$PYTHON_BIN" -m pip install PyQt6
fi
echo "✓ PyQt6 is available"

# 4. Create directories
mkdir -p "$BIN_DIR" "$APPS_DIR" "$AUTOSTART_DIR" "$ICONS_SCALABLE_DIR" "$ICONS_PNG_DIR"

# 5. Install launcher wrapper in ~/.local/bin
WRAPPER="${BIN_DIR}/stickto"
cat <<EOF > "$WRAPPER"
#!/usr/bin/env bash
# Wrapper launcher for StickTo
export QT_QPA_PLATFORM="\${QT_QPA_PLATFORM:-xcb}"
exec "${PYTHON_BIN}" "${SRC_DIR}/stickto.py" "\$@"
EOF
chmod +x "$WRAPPER"
echo "✓ Installed executable: $WRAPPER"

# 6. Install pip package in editable mode if pip is available
if "$PYTHON_BIN" -m pip --version >/dev/null 2>&1; then
    echo "Registering python package..."
    "$PYTHON_BIN" -m pip install --no-deps -e "$SRC_DIR" >/dev/null 2>&1 || true
fi

# 7. Install icons
if [[ -f "${SRC_DIR}/stickto.svg" ]]; then
    cp -f "${SRC_DIR}/stickto.svg" "${ICONS_SCALABLE_DIR}/stickto.svg"
    echo "✓ Installed scalable icon: ${ICONS_SCALABLE_DIR}/stickto.svg"
fi

# Update icon cache if tool exists
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -f -t "${HOME}/.local/share/icons/hicolor" >/dev/null 2>&1 || true
fi

# 8. Install desktop launcher
DESKTOP_FILE="${APPS_DIR}/stickto.desktop"
cp -f "${SRC_DIR}/stickto.desktop" "$DESKTOP_FILE"
chmod +x "$DESKTOP_FILE"
echo "✓ Installed desktop entry: $DESKTOP_FILE"

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APPS_DIR" >/dev/null 2>&1 || true
fi

# 9. Configure autostart
AUTOSTART_FILE="${AUTOSTART_DIR}/stickto.desktop"
cp -f "${SRC_DIR}/stickto.desktop" "$AUTOSTART_FILE"
chmod +x "$AUTOSTART_FILE"
echo "✓ Installed autostart entry: $AUTOSTART_FILE"

echo "==========================================="
echo " StickTo successfully installed!"
echo "==========================================="
echo "• Command:   stickto"
echo "• Desktop:   StickTo in your application launcher"
echo "• Autostart: Enabled on login (~/.config/autostart/stickto.desktop)"
echo "• Uninstall: Run ./uninstall.sh anytime"
echo "==========================================="
