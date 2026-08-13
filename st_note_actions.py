"""ActionsMixin — color, font, header toggle, state, close."""

from PyQt6.QtWidgets import QApplication

from st_config import COLORS, TEXT_COLOR


class ActionsMixin:
    """Mixed into StickyNote for color/font/toggle/state/close actions."""

    def _apply_text_style(self, font_size):
        self.text_edit.setStyleSheet(
            f"QTextEdit {{ background-color: {self.bg}; border: none;"
            f" color: {TEXT_COLOR}; padding: 6px; font-size: {font_size}px; }}")

    def _apply_slider_style(self):
        self.font_slider.setStyleSheet(
            f"QSlider::groove:horizontal {{ border: none; height: 4px;"
            f" background: {self.hdr}; }}"
            f"QSlider::handle:horizontal {{ background: #888; width: 10px;"
            f" margin: -3px 0; border-radius: 5px; }}")

    def _on_font_size_changed(self, size):
        self._apply_text_style(size)
        self.app.save_debounced()

    def _set_color(self, idx):
        self._color_idx = idx % len(COLORS)
        _, self.bg, self.hdr = COLORS[self._color_idx]
        self.setStyleSheet(f"background-color: {self.bg};")
        self._header.setStyleSheet(f"background-color: {self.hdr};")
        self._bottom.setStyleSheet(f"background-color: {self.bg};")
        self._grip.setStyleSheet(
            f"background-color: {self.hdr};"
            "border-bottom-right-radius: 4px;")
        self._apply_slider_style()
        self._apply_text_style(self.font_slider.value())
        self.app.save()

    def _toggle_header(self):
        self._header_visible = not self._header_visible
        self._header.setVisible(self._header_visible)
        self.app.save()

    def _add_note_nearby(self):
        offset = 30
        new_x = self.x() + offset
        new_y = self.y() + offset
        screen = QApplication.primaryScreen().availableGeometry()
        if new_x + 220 > screen.right():
            new_x = self.x() - offset - 220
        if new_y + 160 > screen.bottom():
            new_y = self.y() - offset - 160
        state = {
            "x": new_x, "y": new_y,
            "w": self.width(), "h": self.height(),
            "color_idx": self._color_idx,
        }
        self.app.new_note(state)
        self.app.save()

    def get_state(self):
        return {
            "text": self.text_edit.toPlainText(),
            "x": self.x(), "y": self.y(),
            "w": self.width(), "h": self.height(),
            "target_wid": self.target_wid,
            "target_name": getattr(self, "target_name", ""),
            "offset_x": self.offset_x,
            "offset_y": self.offset_y,
            "font_size": self.font_slider.value(),
            "header_visible": self._header_visible,
            "color_idx": self._color_idx,
        }

    def close_note(self):
        if self in self.app.notes:
            self.app.notes.remove(self)
        if self._poll_timer:
            self._poll_timer.stop()
        self.app.save()
        self.close()
