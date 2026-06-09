"""
ui/toolbar.py
-------------
ClipMark 도구 선택 툴바.

역할:
    각 편집 도구(Rectangle, Arrow, Highlighter, BlackBox, Blur, Mosaic, Text)에
    대응하는 아이콘 버튼과 색상 선택기, 두께 슬라이더를 제공한다.
    선택된 도구와 스타일 옵션을 Canvas에 전달한다.

주요 클래스/함수:
    Toolbar(QWidget)
        tool_selected     — Signal(str): 도구 이름 변경 시 발행
        color_changed     — Signal(str): 색상 변경 시 발행
        thickness_changed — Signal(int): 두께 변경 시 발행
        set_active_tool(name: str) — 외부에서 단축키로 도구 변경 시 사용

의존성:
    PySide6.QtWidgets
    PySide6.QtCore (Signal)
"""

from PySide6.QtCore import Signal
from PySide6.QtGui import QColor, QIcon, QPixmap
from PySide6.QtWidgets import (
    QButtonGroup,
    QColorDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QToolButton,
    QWidget,
)
from PySide6.QtCore import Qt

# (내부 이름, 버튼 표시 레이블)
_TOOLS: list[tuple[str, str]] = [
    ("rect",        "Rect"),
    ("arrow",       "Arrow"),
    ("highlighter", "Hi-lite"),
    ("blackbox",    "BlackBox"),
    ("blur",        "Blur"),
    ("mosaic",      "Mosaic"),
    ("text",        "Text"),
]

# 색상 변경이 의미 없는 도구 (버튼 비활성화)
_NO_COLOR_TOOLS: frozenset[str] = frozenset({"blackbox", "blur", "mosaic"})

# 두께 변경이 의미 없는 도구
_NO_THICKNESS_TOOLS: frozenset[str] = frozenset({"blackbox", "highlighter", "text"})


def _color_icon(hex_color: str, size: int = 16) -> QIcon:
    """단색 정사각형 아이콘을 생성한다."""
    pixmap = QPixmap(size, size)
    pixmap.fill(QColor(hex_color))
    return QIcon(pixmap)


class Toolbar(QWidget):

    tool_selected = Signal(str)       # "rect" | "arrow" | ...
    color_changed = Signal(str)       # "#RRGGBB"
    thickness_changed = Signal(int)   # 1 ~ 10

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self._current_color: str = "#FF0000"
        self._current_tool: str = ""

        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(6)

        # ── 도구 버튼 그룹 ──────────────────────────────────────────
        self._btn_group = QButtonGroup(self)
        self._btn_group.setExclusive(True)
        self._tool_buttons: dict[str, QToolButton] = {}

        for name, label in _TOOLS:
            btn = QToolButton()
            btn.setText(label)
            btn.setCheckable(True)
            btn.setToolTip(name)
            btn.setFixedHeight(30)
            self._btn_group.addButton(btn)
            self._tool_buttons[name] = btn
            layout.addWidget(btn)
            btn.clicked.connect(lambda checked, n=name: self._on_tool_clicked(n))

        layout.addSpacing(8)

        # ── 색상 선택 버튼 ─────────────────────────────────────────
        self._color_btn = QPushButton()
        self._color_btn.setFixedSize(30, 30)
        self._color_btn.setToolTip("색상 선택")
        self._color_btn.setIcon(_color_icon(self._current_color))
        self._color_btn.clicked.connect(self._on_color_clicked)
        layout.addWidget(self._color_btn)

        layout.addSpacing(4)

        # ── 두께 슬라이더 ─────────────────────────────────────────
        layout.addWidget(QLabel("두께"))
        self._thickness_slider = QSlider(Qt.Orientation.Horizontal)
        self._thickness_slider.setRange(1, 10)
        self._thickness_slider.setValue(2)
        self._thickness_slider.setFixedWidth(80)
        self._thickness_slider.setToolTip("선 두께")
        self._thickness_slider.valueChanged.connect(self._on_thickness_changed)
        layout.addWidget(self._thickness_slider)

        self._thickness_label = QLabel("2")
        self._thickness_label.setFixedWidth(18)
        layout.addWidget(self._thickness_label)

        layout.addStretch()

    # ------------------------------------------------------------------
    # 공개 API
    # ------------------------------------------------------------------

    def set_active_tool(self, name: str) -> None:
        """단축키 등 외부 호출로 도구를 변경한다."""
        btn = self._tool_buttons.get(name)
        if btn is None:
            return
        btn.setChecked(True)
        self._on_tool_clicked(name)

    def current_color(self) -> str:
        return self._current_color

    def current_thickness(self) -> int:
        return self._thickness_slider.value()

    # ------------------------------------------------------------------
    # 슬롯
    # ------------------------------------------------------------------

    def _on_tool_clicked(self, name: str) -> None:
        self._current_tool = name
        self._color_btn.setEnabled(name not in _NO_COLOR_TOOLS)
        self._thickness_slider.setEnabled(name not in _NO_THICKNESS_TOOLS)
        self.tool_selected.emit(name)

    def _on_color_clicked(self) -> None:
        color = QColorDialog.getColor(
            QColor(self._current_color), self, "색상 선택"
        )
        if color.isValid():
            self._current_color = color.name()
            self._color_btn.setIcon(_color_icon(self._current_color))
            self.color_changed.emit(self._current_color)

    def _on_thickness_changed(self, value: int) -> None:
        self._thickness_label.setText(str(value))
        self.thickness_changed.emit(value)
