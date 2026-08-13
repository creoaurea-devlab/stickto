"""MenuMixin — context menu construction and display."""

from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import QMenu

from st_config import COLORS, TEXT_COLOR
from st_xdotool import list_x11_windows


class MenuMixin:
    """Mixed into StickyNote for right-click context menu."""

    def _show_menu_at(self, pos):
        menu = QMenu(self)
        menu.setStyleSheet(
            f"QMenu {{ background-color: {self.bg}; color: {TEXT_COLOR};"
            f" border: 1px solid {self.hdr}; }}"
            f"QMenu::item:selected {{ background-color: {self.hdr}; }}")

        self._add_header_toggle(menu)
        menu.addSeparator()
        self._add_pin_menu(menu)
        menu.addSeparator()
        self._add_color_menu(menu)
        menu.addSeparator()
        self._add_new_note_action(menu)
        menu.addSeparator()
        self._add_close_action(menu)
        menu.exec(pos)

    def _add_header_toggle(self, menu):
        if self._header_visible:
            act = QAction("Hide header", self)
        else:
            act = QAction("Show header", self)
        act.triggered.connect(self._toggle_header)
        menu.addAction(act)

    def _add_pin_menu(self, menu):
        if self.target_wid:
            title = getattr(self, "target_name", "") or f"window {self.target_wid}"
            display_title = title if len(title) <= 20 else title[:19] + "…"
            act = QAction(f"📌 Unpin from '{display_title}'", self)
            act.triggered.connect(self._unpin)
            menu.addAction(act)
        else:
            # Primary action: interactive click to target window
            act_target = QAction("🎯 Pin to target window (Click to pick)...", self)
            act_target.triggered.connect(self._pin_by_click)
            menu.addAction(act_target)

            # Secondary option: pick from list of detected windows
            win_menu = menu.addMenu("  Select from open windows...")
            windows = list_x11_windows()
            if windows:
                for wid, name in windows:
                    act = QAction(name, self)
                    act.triggered.connect(
                        lambda checked, w=wid: self._complete_pin(w))
                    win_menu.addAction(act)
            else:
                act = QAction("(no other X11 windows found)", self)
                act.setEnabled(False)
                win_menu.addAction(act)

    def _add_color_menu(self, menu):
        color_menu = menu.addMenu("Color")
        for i, (name, _bg, _hdr) in enumerate(COLORS):
            act = QAction(name, self)
            act.triggered.connect(
                lambda checked, idx=i: self._set_color(idx))
            color_menu.addAction(act)

    def _add_new_note_action(self, menu):
        act = QAction("New note", self)
        act.triggered.connect(self._add_note_nearby)
        menu.addAction(act)

    def _add_close_action(self, menu):
        act = QAction("Close", self)
        act.triggered.connect(self.close_note)
        menu.addAction(act)
