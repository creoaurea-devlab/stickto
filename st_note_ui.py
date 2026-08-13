"""StickyNoteUI — base widget class that builds the note UI."""

from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QLabel, QPushButton, QSizePolicy,
)
from PyQt6.QtCore import Qt, QTimer, QPoint

from st_config import COLORS, DEFAULT_COLOR, TEXT_COLOR
from st_note_bottombar import build_bottom_bar


class StickyNoteUI(QWidget):
    """Base class for sticky note widget. Builds header, text, bottom bar."""

    def __init__(self, app, text="", x=100, y=100, w=220, h=160,
                 target_wid=None, target_name=None, offset_x=10, offset_y=80, font_size=13,
                 header_visible=True, color_idx=DEFAULT_COLOR):
        super().__init__()
        self.app = app
        self.target_wid = str(target_wid) if target_wid else None
        self.target_name = target_name or ""
        self.offset_x = offset_x
        self.offset_y = offset_y
        self._dragging = False
        self._drag_offset = QPoint()
        self._resize_dragging = False
        self._resize_start = QPoint()
        self._resize_size = (0, 0)
        self._poll_timer = None
        self._track_failures = 0
        self._is_targeting = False
        self._init_x = x
        self._init_y = y
        self._init_w = w
        self._init_h = h
        self._shown_once = False
        self._color_idx = color_idx % len(COLORS)
        self.bg = COLORS[self._color_idx][1]
        self.hdr = COLORS[self._color_idx][2]
        self._header_visible = header_visible

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setMinimumSize(120, 80)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.setStyleSheet(f"background-color: {self.bg};")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._build_header(layout)
        self._build_text_area(layout, text, font_size)
        build_bottom_bar(self, layout, font_size)

        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(
            lambda pos: self._show_menu_at(self.mapToGlobal(pos))
        )

        self._update_pin_label()
        if self.target_wid:
            self.start_tracking()

    def _build_header(self, layout):
        header = QWidget()
        header.setFixedHeight(28)
        header.setStyleSheet(f"background-color: {self.hdr};")
        header.setMouseTracking(True)
        h = QHBoxLayout(header)
        h.setContentsMargins(4, 2, 4, 2)
        h.setSpacing(4)

        # Interactive Pin Button
        self.pin_btn = QPushButton("📍")
        self.pin_btn.setFixedSize(22, 22)
        self.pin_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.pin_btn.clicked.connect(self._on_pin_clicked)
        h.addWidget(self.pin_btn)

        # Pin Status / Window Title Label
        self.pin_label = QLabel("")
        self.pin_label.setStyleSheet("color: #555; font-size: 10px;")
        self.pin_label.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        h.addWidget(self.pin_label)
        h.addStretch()

        add_btn = QPushButton("+")
        add_btn.setFixedSize(22, 22)
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.setToolTip("New note")
        add_btn.setStyleSheet(
            "QPushButton { border: none; font-weight: bold;"
            " color: #333; font-size: 14px; }"
            "QPushButton:hover { background-color: #a0d080; border-radius: 3px; }")
        add_btn.clicked.connect(self._add_note_nearby)
        h.addWidget(add_btn)

        close_btn = QPushButton("×")
        close_btn.setFixedSize(22, 22)
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.setToolTip("Close note")
        close_btn.setStyleSheet(
            "QPushButton { border: none; font-weight: bold;"
            " color: #333; font-size: 14px; }"
            "QPushButton:hover { background-color: #e07070; color: white; border-radius: 3px; }")
        close_btn.clicked.connect(self.close_note)
        h.addWidget(close_btn)
        layout.addWidget(header)
        self._header = header

    def _on_pin_clicked(self):
        if self.target_wid:
            self._unpin()
        else:
            self._pin_by_click()

    def _build_text_area(self, layout, text, font_size):
        self.text_edit = QTextEdit()
        self.text_edit.setPlainText(text)
        self._apply_text_style(font_size)
        self.text_edit.setContextMenuPolicy(
            Qt.ContextMenuPolicy.CustomContextMenu)
        self.text_edit.customContextMenuRequested.connect(
            lambda pos: self._show_menu_at(self.text_edit.mapToGlobal(pos)))
        self.text_edit.textChanged.connect(self.app.save_debounced)
        layout.addWidget(self.text_edit)

    def showEvent(self, event):
        super().showEvent(event)
        if not self._shown_once:
            self._shown_once = True
            QTimer.singleShot(50, self._force_geometry)

    def _force_geometry(self):
        self.resize(self._init_w, self._init_h)
        screen = QApplication.primaryScreen().availableGeometry()
        x = max(screen.left(), min(self._init_x, screen.right() - 100))
        y = max(screen.top(), min(self._init_y, screen.bottom() - 50))
        self.move(x, y)
        self.raise_()

    def _update_pin_label(self):
        if self.target_wid:
            title = self.target_name or f"window {self.target_wid}"
            self.pin_btn.setText("📌")
            self.pin_btn.setStyleSheet(
                "QPushButton { border: none; font-size: 13px; color: #222;"
                " background-color: rgba(255, 215, 0, 0.6); border-radius: 3px; }"
                "QPushButton:hover { background-color: #ff9800; color: #fff; }")
            self.pin_btn.setToolTip(f"Pinned to: {title}\nClick to unpin")
            display_title = title if len(title) <= 12 else title[:11] + "…"
            self.pin_label.setText(display_title)
            self.pin_label.setStyleSheet("color: #333; font-size: 10px; font-weight: bold;")
        elif getattr(self, "_is_targeting", False):
            self.pin_btn.setText("🎯")
            self.pin_btn.setStyleSheet(
                "QPushButton { border: none; font-size: 13px; color: #fff;"
                " background-color: #d32f2f; border-radius: 3px; }")
            self.pin_btn.setToolTip("Targeting mode active — click any window on screen")
            self.pin_label.setText("🎯 Click window...")
            self.pin_label.setStyleSheet("color: #d32f2f; font-size: 10px; font-weight: bold;")
        else:
            self.pin_btn.setText("📍")
            self.pin_btn.setStyleSheet(
                "QPushButton { border: none; font-size: 13px; color: #444; }"
                "QPushButton:hover { background-color: rgba(0,0,0,0.12); border-radius: 3px; }")
            self.pin_btn.setToolTip("Pin to target window (click any window to follow it)")
            self.pin_label.setText("")
            self.pin_label.setStyleSheet("color: #555; font-size: 10px;")
