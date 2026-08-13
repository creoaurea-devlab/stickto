"""StickToApp — manages notes, persistence, and lifecycle."""

import os
import json

from PyQt6.QtCore import QTimer

from st_config import CONFIG_DIR, NOTES_FILE, SAVE_DEBOUNCE_MS
from st_note import StickyNote


class StickToApp:
    """Application controller: creates, loads, saves, and quits notes."""

    _VALID_KEYS = {
        "text", "x", "y", "w", "h",
        "target_wid", "target_name", "offset_x", "offset_y",
        "font_size", "header_visible", "color_idx",
    }

    def __init__(self):
        self.notes = []
        os.makedirs(CONFIG_DIR, exist_ok=True)
        self._save_timer = None
        self._qapp = None

    def new_note(self, state=None):
        if state:
            state = {k: v for k, v in state.items() if k in self._VALID_KEYS}
        note = StickyNote(self, **(state or {}))
        self.notes.append(note)
        note._header.installEventFilter(note)
        note._grip.installEventFilter(note)
        note.show()
        return note

    def load_notes(self):
        if not os.path.exists(NOTES_FILE):
            return
        try:
            with open(NOTES_FILE) as f:
                data = json.load(f)
            for state in data:
                self.new_note(state)
        except Exception as e:
            print(f"Load failed: {e}")

    def save_debounced(self):
        if self._save_timer:
            self._save_timer.stop()
        else:
            self._save_timer = QTimer()
            self._save_timer.setSingleShot(True)
            self._save_timer.timeout.connect(self.save)
        self._save_timer.start(SAVE_DEBOUNCE_MS)

    def save(self):
        data = [n.get_state() for n in self.notes]
        try:
            with open(NOTES_FILE, "w") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Save failed: {e}")

    def run(self):
        self.load_notes()
        if not self.notes:
            self.new_note()

    def quit(self):
        self.save()
        for note in self.notes:
            if note._poll_timer:
                note._poll_timer.stop()
