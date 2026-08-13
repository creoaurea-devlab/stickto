# 📌 StickTo

**Sticky notes that stay on top and dynamically follow target windows on Linux.**

StickTo is a lightweight, responsive sticky notes application built with Python and PyQt6 for Linux (X11 & Wayland). Its killer feature is **Target Window Pinning**: click any window (like your IDE, terminal, browser, or CAD tool) to pin a sticky note to it, and the note will smoothly follow that window wherever you move it across your screen.

---

## ✨ Features

- 🎯 **Target Window Pinning**: Click the `📍` pin icon (or right-click menu) and click ANY window on your screen to attach the sticky note. The note tracks the target window in real-time as you drag it.
- 📌 **Always on Top**: Keeps notes visible over active workspaces and applications.
- 🎨 **6 Pastel Color Themes**: Yellow, Pink, Blue, Green, Orange, and White note colors.
- 🔤 **Real-Time Font Scaling**: Integrated slider to easily adjust text size from 6px to 72px.
- 💾 **Auto-Save & Persistence**: Notes automatically save state (text, coordinates, dimensions, colors, pinned targets) with debounce to `~/.config/stickto/notes.json` and restore seamlessly on reboot.
- 🚀 **1-Click Linux Packaging & Autostart**: Automated installer script adds `stickto` to `$PATH`, registers the FreeDesktop application launcher, adds scalable icons, and sets up login autostart (`~/.config/autostart/`).
- 🖥️ **Wayland & X11 Compatible**: Forces `QT_QPA_PLATFORM=xcb` (XWayland) mode so window coordinates and pin-to-window work reliably across modern Wayland and X11 desktop environments (GNOME, KDE, XFCE, Sway, i3, etc.).

---

## 🚀 Quick Install & Autostart

Run the installer from the repository root:

```bash
./install.sh
```

The installer will:
1. Validate system dependencies (`python3`, `PyQt6`, `xdotool`).
2. Install the `stickto` executable wrapper to `~/.local/bin/stickto`.
3. Install desktop application launcher to `~/.local/share/applications/stickto.desktop`.
4. Install scalable vector app icon to `~/.local/share/icons/hicolor/scalable/apps/stickto.svg`.
5. Enable autostart on user login via `~/.config/autostart/stickto.desktop`.

### Uninstall

To cleanly remove the application launcher, autostart entry, and icons:

```bash
./uninstall.sh
```

---

## 🎮 Controls & Usage

| Action | Control |
| :--- | :--- |
| **Move Note** | Drag the top header bar |
| **Resize Note** | Drag the bottom-right corner grip |
| **Pin / Target Window** | Click the `📍` button in header (or right-click → *Pin to target window*), then click the target window |
| **Unpin Window** | Click the `📌` button in header (or right-click → *Unpin from window*) |
| **Adjust Font Size** | Drag the bottom-left slider |
| **Create New Note** | Click `+` in header bar or right-click → *New note* |
| **Context Menu** | Right-click anywhere on the note |
| **Change Color** | Right-click → *Color* → select palette |
| **Hide / Show Header** | Right-click → *Hide header* / *Show header* |
| **Close Note** | Click `×` in header or right-click → *Close* |

---

## 📦 Requirements

- **Python 3.8+**
- **PyQt6**: `pip install PyQt6`
- **xdotool**: `sudo apt install xdotool` (enables interactive window selection and position tracking)

---

## 🏗️ Architecture

```
stickto/
├── stickto.py           # Application entry point & Qt initialisation
├── st_app.py            # App controller, note state lifecycle, JSON persistence
├── st_config.py         # Global palette colors, debounce timers, paths
├── st_note.py           # Combined StickyNote widget
├── st_note_ui.py        # Base note widget layout, header bar, text area
├── st_note_actions.py   # State serialization, font styling, note cloning
├── st_note_drag.py      # Window move & resize mouse event filters
├── st_note_bottombar.py # Bottom bar with font slider & resize handle
├── st_note_menu.py      # Right-click context menu builder
├── st_note_tracking.py  # Window tracking loop, geometry calculation, unpinning
├── st_xdotool.py        # Subprocess wrapper for xdotool selectwindow & geometry
├── stickto.svg          # Modern scalable vector icon
├── stickto.desktop      # FreeDesktop XDG desktop entry
├── install.sh           # Automated Linux installer
├── uninstall.sh         # Automated Linux uninstaller
└── pyproject.toml       # Python package build configuration
```

---

## 📄 License

MIT License. See [LICENSE](LICENSE) for details.
