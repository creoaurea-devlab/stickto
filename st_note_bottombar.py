"""Bottom bar builder — font slider and resize grip."""

from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QSlider
from PyQt6.QtCore import Qt

from st_config import TEXT_COLOR


def build_bottom_bar(note, layout, font_size):
    """Create the bottom bar with font slider and resize grip."""
    bottom = QWidget()
    bottom.setFixedHeight(20)
    bottom.setStyleSheet(f"background-color: {note.bg};")
    bottom.setMouseTracking(True)
    b = QHBoxLayout(bottom)
    b.setContentsMargins(4, 0, 0, 0)
    b.setSpacing(2)

    font_label = QLabel("A")
    font_label.setStyleSheet(f"color: {TEXT_COLOR}; font-size: 8px;")
    font_label.setAttribute(
        Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
    b.addWidget(font_label)

    note.font_slider = QSlider(Qt.Orientation.Horizontal)
    note.font_slider.setRange(6, 72)
    note.font_slider.setValue(font_size)
    note.font_slider.setFixedWidth(80)
    note._apply_slider_style()
    note.font_slider.valueChanged.connect(note._on_font_size_changed)
    b.addWidget(note.font_slider)
    b.addStretch()

    grip = QWidget()
    grip.setFixedSize(16, 16)
    grip.setStyleSheet(
        f"background-color: {note.hdr};"
        "border-bottom-right-radius: 4px;")
    grip.setMouseTracking(True)
    grip.setCursor(Qt.CursorShape.SizeFDiagCursor)
    b.addWidget(grip)
    layout.addWidget(bottom)

    note._bottom = bottom
    note._grip = grip
    if not note._header_visible:
        note._header.setVisible(False)
