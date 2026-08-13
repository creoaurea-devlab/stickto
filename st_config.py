"""stickto configuration constants."""

import os

CONFIG_DIR = os.path.expanduser("~/.config/stickto")
NOTES_FILE = os.path.join(CONFIG_DIR, "notes.json")

POLL_MS = 100
TRACK_RETRIES = 5
SAVE_DEBOUNCE_MS = 800

COLORS = [
    ("Yellow", "#fff9b0", "#f0e080"),
    ("Pink",   "#ffd0e0", "#e0a0b0"),
    ("Blue",   "#d0e8ff", "#a0c0e0"),
    ("Green",  "#d0f0d0", "#a0d0a0"),
    ("Orange", "#ffe0b0", "#e0c080"),
    ("White",  "#ffffff", "#e0e0e0"),
]
DEFAULT_COLOR = 0
TEXT_COLOR = "#333333"
