"""DragResizeMixin — event filter, drag-to-move, drag-to-resize."""

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QMouseEvent

from st_xdotool import get_window_geometry


class DragResizeMixin:
    """Mixed into StickyNote for mouse drag and resize handling."""

    def eventFilter(self, obj, event):
        if obj == self._header:
            return self._handle_header_event(event)
        elif obj == self._grip:
            return self._handle_grip_event(event)
        return super().eventFilter(obj, event)

    def _handle_header_event(self, event):
        if event.type() == QMouseEvent.Type.MouseButtonPress:
            if event.button() == Qt.MouseButton.RightButton:
                self._show_menu_at(event.globalPosition().toPoint())
                return True
            self._on_header_press(event)
            return True
        elif event.type() == QMouseEvent.Type.MouseMove:
            self._on_header_motion(event)
            return True
        elif event.type() == QMouseEvent.Type.MouseButtonRelease:
            self._on_header_release(event)
            return True
        return False

    def _handle_grip_event(self, event):
        if event.type() == QMouseEvent.Type.MouseButtonPress:
            self._on_grip_press(event)
            return True
        elif event.type() == QMouseEvent.Type.MouseMove:
            self._on_grip_motion(event)
            return True
        elif event.type() == QMouseEvent.Type.MouseButtonRelease:
            self._on_grip_release(event)
            return True
        return False

    def _on_header_press(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._dragging = True
            self._drag_offset = event.globalPosition().toPoint() - self.pos()

    def _on_header_motion(self, event):
        if self._dragging:
            new_pos = event.globalPosition().toPoint() - self._drag_offset
            self.move(new_pos)
            if self.target_wid:
                geo = get_window_geometry(self.target_wid)
                if geo:
                    self.offset_x = new_pos.x() - geo["x"]
                    self.offset_y = new_pos.y() - geo["y"]

    def _on_header_release(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._dragging:
            self._dragging = False
            self.app.save()

    def _on_grip_press(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._resize_dragging = True
            self._resize_start = event.globalPosition().toPoint()
            self._resize_size = (self.width(), self.height())

    def _on_grip_motion(self, event):
        if self._resize_dragging:
            p = event.globalPosition().toPoint()
            dw = p.x() - self._resize_start.x()
            dh = p.y() - self._resize_start.y()
            self.resize(max(120, self._resize_size[0] + dw),
                        max(80, self._resize_size[1] + dh))

    def _on_grip_release(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._resize_dragging:
            self._resize_dragging = False
            self.app.save()
