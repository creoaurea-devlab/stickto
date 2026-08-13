"""TrackingMixin — pin to window, track position, unpin."""

import os
import threading

from PyQt6.QtCore import QTimer

from st_config import POLL_MS, TRACK_RETRIES
from st_xdotool import get_window_geometry, get_window_name, select_window_interactive


class TrackingMixin:
    """Mixed into StickyNote for window pinning and position tracking."""

    def _pin_by_click(self):
        """Interactively prompt user to click target window with mouse target crosshair."""
        if not os.environ.get("DISPLAY"):
            print("ERROR: No DISPLAY — pin-to-window requires X11/XWayland.")
            return

        if getattr(self, "_is_targeting", False):
            return

        self._is_targeting = True
        self.pin_label.setText("🎯 Click window...")
        self.pin_label.setStyleSheet("color: #b22222; font-size: 10px; font-weight: bold;")
        self.pin_btn.setText("🎯")
        self.pin_btn.setToolTip("Click any window to pin (or wait to cancel)...")

        def do_select():
            wid = select_window_interactive(timeout=25)
            self._is_targeting = False
            if not wid:
                print("Target selection cancelled or timed out.")
                QTimer.singleShot(0, self._pin_failed)
                return

            # Check if clicked window is any stickto note
            app_wids = set()
            for note in getattr(self.app, "notes", []):
                try:
                    w = str(note.winId().__int__())
                    app_wids.add(w)
                except Exception:
                    pass

            if wid in app_wids:
                print("Cannot pin to a sticky note.")
                QTimer.singleShot(0, self._pin_failed)
                return

            QTimer.singleShot(0, lambda: self._complete_pin(wid))

        threading.Thread(target=do_select, daemon=True).start()

    def _pin_failed(self):
        self._is_targeting = False
        self._update_pin_label()

    def _complete_pin(self, wid):
        self._is_targeting = False
        geo = get_window_geometry(wid)
        if not geo:
            print("Could not get window geometry — pin failed.")
            self._pin_failed()
            return

        name = get_window_name(wid)
        pos = self.pos()
        self.offset_x = pos.x() - geo["x"]
        self.offset_y = pos.y() - geo["y"]
        self.target_wid = str(wid)
        self.target_name = name
        self._track_failures = 0
        self._update_pin_label()
        self.start_tracking()
        self.app.save()

    def start_tracking(self):
        if self._poll_timer:
            self._poll_timer.stop()
        self._poll_timer = QTimer(self)
        self._poll_timer.timeout.connect(self._track_target)
        self._poll_timer.start(POLL_MS)

    def _track_target(self):
        if not self.target_wid or self._dragging:
            return
        geo = get_window_geometry(self.target_wid)
        if not geo or "x" not in geo:
            self._track_failures += 1
            if self._track_failures >= TRACK_RETRIES:
                self.target_wid = None
                self.target_name = ""
                self._track_failures = 0
                self._update_pin_label()
                if self._poll_timer:
                    self._poll_timer.stop()
                    self._poll_timer = None
                print("Target window closed — unpinned.")
            return
        self._track_failures = 0
        self.move(geo["x"] + self.offset_x, geo["y"] + self.offset_y)

    def _unpin(self):
        self.target_wid = None
        self.target_name = ""
        self._track_failures = 0
        self._is_targeting = False
        if self._poll_timer:
            self._poll_timer.stop()
            self._poll_timer = None
        self._update_pin_label()
        self.app.save()
