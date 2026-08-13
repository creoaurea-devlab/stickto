#!/usr/bin/env bash
# StickTo — Linux Uninstaller
set -euo pipefail

BIN_DIR="${HOME}/.local/bin"
APPS_DIR="${HOME}/.local/share/applications"
AUTOSTART_DIR="${HOME}/.config/autostart"
ICONS_SCALABLE_DIR="${HOME}/.local/share/icons/hicolor/scalable/apps"
ICONS_PNG_DIR="${HOME}/.local/share/icons/hicolor/256x256/apps"

echo "==========================================="
echo " Uninstalling StickTo..."
echo "==========================================="

rm -f "${BIN_DIR}/stickto"
rm -f "${APPS_DIR}/stickto.desktop"
rm -f "${AUTOSTART_DIR}/stickto.desktop"
rm -f "${ICONS_SCALABLE_DIR}/stickto.svg"
rm -f "${ICONS_PNG_DIR}/stickto.png"

# Unregister pip package if present
PYTHON_BIN="$(which python3 2>/dev/null || true)"
if [[ -n "$PYTHON_BIN" ]] && "$PYTHON_BIN" -m pip --version >/dev/null 2>&1; then
    "$PYTHON_BIN" -m pip uninstall -y stickto >/dev/null 2>&1 || true
fi

# Refresh desktop & icon databases
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APPS_DIR" >/dev/null 2>&1 || true
fi

if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -f -t "${HOME}/.local/share/icons/hicolor" >/dev/null 2>&1 || true
fi

echo "✓ StickTo launcher, desktop entry, autostart, and icons removed."
echo "Note: Notes in ~/.config/stickto/ were preserved."
echo "==========================================="
