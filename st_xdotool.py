"""xdotool wrapper functions for X11/XWayland window operations."""

import subprocess


def select_window_interactive(timeout=30):
    """
    Interactively prompt user to click a target window with their mouse.
    xdotool selectwindow turns mouse cursor into a target/crosshair.
    Returns the selected window ID as a string, or None if cancelled/timed out.
    """
    try:
        r = subprocess.run(
            ["xdotool", "selectwindow"],
            capture_output=True, text=True, timeout=timeout,
        )
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    except Exception as e:
        print(f"select_window_interactive error: {e}")
    return None


def list_x11_windows():
    """Return list of (wid, name) for visible X11/XWayland windows."""
    try:
        r = subprocess.run(
            ["xdotool", "search", "--onlyvisible", "--class", ""],
            capture_output=True, text=True, timeout=5,
        )
        if r.returncode != 0:
            return []
        windows = []
        seen_names = set()
        for wid in r.stdout.strip().split("\n"):
            wid = wid.strip()
            if not wid:
                continue
            name = get_window_name(wid)
            # Skip empty, generic, or duplicate window names
            if name and not name.startswith("window ") and name != "stickto":
                if name not in seen_names:
                    seen_names.add(name)
                    windows.append((wid, name))
        return windows
    except Exception:
        return []


def get_window_name(wid):
    """Get the title of an X11 window by ID."""
    try:
        r = subprocess.run(
            ["xdotool", "getwindowname", str(wid)],
            capture_output=True, text=True, timeout=2,
        )
        return r.stdout.strip() if r.returncode == 0 else f"window {wid}"
    except Exception:
        return f"window {wid}"


def get_window_geometry(wid):
    """Return dict with x, y, width, height of an X11 window, or None."""
    try:
        r = subprocess.run(
            ["xdotool", "getwindowgeometry", "--shell", str(wid)],
            capture_output=True, text=True, timeout=2,
        )
        if r.returncode != 0:
            return None
        geo = {}
        for line in r.stdout.strip().split("\n"):
            if "=" in line:
                k, v = line.split("=", 1)
                geo[k.strip().lower()] = int(v.strip())
        return geo
    except Exception:
        return None


def get_active_window():
    """Return the active window ID as a string, or None."""
    try:
        r = subprocess.run(
            ["xdotool", "getactivewindow"],
            capture_output=True, text=True, timeout=5,
        )
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    except Exception:
        pass
    return None
