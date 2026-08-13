#!/usr/bin/env python3
"""
stickto — Sticky notes that stay on top and can follow a target window.

Requires: PyQt6, xdotool (for pin-to-window feature)
  pip install PyQt6
  sudo apt install xdotool

Usage:
  python3 stickto.py        # or ./start.sh

Controls:
  - Drag the top bar to move the note
  - Drag the bottom-right corner to resize
  - Right-click for menu (pin to window, new note, color, close)
  - When pinned, the note follows the target window as it moves

Note: On Wayland, the app forces XWayland (X11) mode for window
      positioning. Pin-to-window works with X11/XWayland apps.
"""

import sys
import os
import subprocess

# Ensure script directory is in sys.path so modules can be imported
_script_dir = os.path.dirname(os.path.realpath(__file__))
if _script_dir not in sys.path:
    sys.path.insert(0, _script_dir)

# Force X11/XWayland platform so window positioning works on Wayland.
# Must be set before QApplication is created.
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")


def check_dependencies():
    try:
        subprocess.run(["xdotool", "--version"], capture_output=True, timeout=2)
    except Exception:
        print("WARNING: xdotool not found — pin-to-window will not work.")
        print("Install: sudo apt install xdotool")


def _setup_app_icon(app):
    try:
        from PyQt6.QtGui import QIcon
        candidates = [
            os.path.join(_script_dir, "stickto.svg"),
            os.path.join(_script_dir, "stickto.png"),
            os.path.expanduser("~/.local/share/icons/hicolor/scalable/apps/stickto.svg"),
            os.path.expanduser("~/.local/share/icons/hicolor/256x256/apps/stickto.png"),
        ]
        for path in candidates:
            if os.path.exists(path):
                app.setWindowIcon(QIcon(path))
                break
    except Exception:
        pass


def main():
    check_dependencies()

    is_wayland = bool(os.environ.get("WAYLAND_DISPLAY"))
    if is_wayland:
        print("stickto: Wayland detected — using XWayland (xcb).")
    print(f"stickto starting — DISPLAY={os.environ.get('DISPLAY', '?')}")

    from PyQt6.QtWidgets import QApplication
    from st_app import StickToApp

    app = QApplication(sys.argv)
    app.setApplicationName("stickto")
    app.setDesktopFileName("stickto.desktop")
    _setup_app_icon(app)

    stickto = StickToApp()
    stickto._qapp = app
    stickto.run()
    print(f"stickto running with {len(stickto.notes)} note(s)")

    app.aboutToQuit.connect(stickto.quit)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
