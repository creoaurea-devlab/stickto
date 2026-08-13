"""StickyNote — combines UI base with all behavior mixins."""

from st_note_ui import StickyNoteUI
from st_note_actions import ActionsMixin
from st_note_drag import DragResizeMixin
from st_note_menu import MenuMixin
from st_note_tracking import TrackingMixin


class StickyNote(StickyNoteUI, ActionsMixin, DragResizeMixin,
                 MenuMixin, TrackingMixin):
    """A sticky note widget with drag, resize, color, and pin-to-window."""
    pass
