"""
ui/main_window.py
-----------------
ClipMark 메인 윈도우.

역할:
    QMainWindow를 상속하여 Toolbar, Canvas를 조립하고
    단축키 등록, 메뉴 액션, 창 타이틀 관리를 담당한다.
    ClipboardManager를 통해 시작 시 이미지를 자동 로드한다.

주요 클래스/함수:
    MainWindow(QMainWindow)
        __init__()              — 레이아웃 구성, 단축키 등록
        _load_from_clipboard()  — 앱 시작 시 클립보드 이미지 로드
        _on_copy()              — Ctrl+C: 편집 이미지 클립보드 복사
        _on_save()              — Ctrl+S: PNG 저장 다이얼로그
        _on_paste()             — Ctrl+V: 클립보드 이미지 교체

의존성:
    PySide6.QtWidgets
    ui.toolbar.Toolbar
    ui.canvas.Canvas
    engine.clipboard_manager.ClipboardManager
    engine.annotation_layer.AnnotationLayer
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QFileDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QVBoxLayout,
    QWidget,
)

from clipmark.engine.annotation_layer import AnnotationLayer
from clipmark.engine.clipboard_manager import ClipboardManager
from clipmark.engine.image_engine import ImageEngine
from clipmark.tools.arrow_tool import ArrowTool
from clipmark.tools.base_tool import BaseTool
from clipmark.tools.blackbox_tool import BlackboxTool
from clipmark.tools.blur_tool import BlurTool
from clipmark.tools.highlighter_tool import HighlighterTool
from clipmark.tools.mosaic_tool import MosaicTool
from clipmark.tools.rect_tool import RectTool
from clipmark.tools.text_tool import TextTool
from clipmark.ui.canvas import Canvas
from clipmark.ui.toolbar import Toolbar

_TOOL_KEYS: dict[str, str] = {
    "R": "rect",
    "A": "arrow",
    "H": "highlighter",
    "B": "blackbox",
    "U": "blur",
    "M": "mosaic",
    "T": "text",
}


class MainWindow(QMainWindow):

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("ClipMark")
        self.resize(1024, 768)

        # ── 엔진 / 레이어 인스턴스 ─────────────────────────────────
        self._engine = ImageEngine()
        self._layer = AnnotationLayer()
        self._clipboard = ClipboardManager()

        # ── 위젯 구성 ──────────────────────────────────────────────
        self._toolbar = Toolbar()
        self._canvas = Canvas(self._layer, self._engine)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._toolbar)
        layout.addWidget(self._canvas, stretch=1)
        self.setCentralWidget(central)

        # ── 상태표시줄 힌트 ────────────────────────────────────────
        self._hint_label = QLabel("이미지를 클립보드에서 붙여넣거나 파일을 여세요.")
        self.statusBar().addWidget(self._hint_label)

        # ── 시그널 연결 ────────────────────────────────────────────
        self._toolbar.tool_selected.connect(self._on_tool_selected)
        self._toolbar.color_changed.connect(self._on_color_changed)
        self._toolbar.thickness_changed.connect(self._on_thickness_changed)

        # ── 단축키 등록 ────────────────────────────────────────────
        self._register_shortcuts()

        # ── 현재 활성 도구 인스턴스 ────────────────────────────────
        self._current_tool_name: str = ""
        self._tools: dict[str, BaseTool] = self._build_tools()

        # ── 시작 시 클립보드 이미지 자동 로드 ──────────────────────
        self._load_from_clipboard()

    # ------------------------------------------------------------------
    # 도구 팩토리
    # ------------------------------------------------------------------

    def _build_tools(self) -> dict[str, BaseTool]:
        color = self._toolbar.current_color()
        thick = self._toolbar.current_thickness()
        return {
            "rect":        RectTool(color=color, thickness=thick),
            "arrow":       ArrowTool(color=color, thickness=thick),
            "highlighter": HighlighterTool(color=color),
            "blackbox":    BlackboxTool(),
            "blur":        BlurTool(intensity=thick),
            "mosaic":      MosaicTool(cell_size=thick),
            "text":        TextTool(font_color=color),
        }

    # ------------------------------------------------------------------
    # 단축키
    # ------------------------------------------------------------------

    def _register_shortcuts(self) -> None:
        _sc = lambda seq, slot: QShortcut(QKeySequence(seq), self).activated.connect(slot)

        _sc("Ctrl+Z", self._on_undo)
        _sc("Ctrl+Y", self._on_redo)
        _sc("Ctrl+C", self._on_copy)
        _sc("Ctrl+S", self._on_save)
        _sc("Ctrl+V", self._on_paste)
        _sc("Escape", self._on_escape)

        for key, tool_name in _TOOL_KEYS.items():
            _sc(key, lambda n=tool_name: self._select_tool_by_name(n))

    # ------------------------------------------------------------------
    # 클립보드 / 파일 I/O
    # ------------------------------------------------------------------

    def _load_from_clipboard(self) -> None:
        """시작 시 클립보드에 이미지가 있으면 자동 로드한다."""
        qimage = self._clipboard.get_image()
        if qimage is not None:
            self._layer.clear()
            # clear()가 undo 스냅샷을 남기므로, 새 이미지 로드 시 스택 완전 초기화
            self._layer._undo_stack.clear()
            self._layer._redo_stack.clear()
            self._canvas.set_image(qimage)
            self._set_hint("클립보드 이미지를 로드했습니다.")

    def _on_paste(self) -> None:
        """Ctrl+V: 클립보드의 이미지로 현재 작업을 교체한다."""
        qimage = self._clipboard.get_image()
        if qimage is None:
            self._set_hint("클립보드에 이미지가 없습니다.")
            return
        self._layer.clear()
        self._layer._undo_stack.clear()
        self._layer._redo_stack.clear()
        self._canvas.set_image(qimage)
        self._set_hint("클립보드 이미지를 붙여넣었습니다.")

    def _on_copy(self) -> None:
        """Ctrl+C: 편집된 이미지를 클립보드로 복사한다."""
        if self._canvas._original_np is None:
            return
        rendered = self._engine.render(
            self._canvas._original_np, self._layer.get_all()
        )
        self._clipboard.set_image(rendered)
        self._set_hint("편집 이미지를 클립보드에 복사했습니다.")

    def _on_save(self) -> None:
        """Ctrl+S: PNG 파일로 저장한다."""
        if self._canvas._original_np is None:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "PNG로 저장", "", "PNG 이미지 (*.png)"
        )
        if not path:
            return
        if not path.lower().endswith(".png"):
            path += ".png"
        rendered = self._engine.render(
            self._canvas._original_np, self._layer.get_all()
        )
        qimage = self._engine.numpy_to_qimage(rendered)
        if qimage.save(path, "PNG"):
            self._set_hint(f"저장 완료: {path}")
        else:
            QMessageBox.warning(self, "저장 실패", f"파일을 저장할 수 없습니다:\n{path}")

    # ------------------------------------------------------------------
    # Undo / Redo / ESC
    # ------------------------------------------------------------------

    def _on_undo(self) -> None:
        self._layer.undo()
        self._set_hint("실행 취소" if self._layer.can_undo() else "더 이상 취소할 작업이 없습니다.")

    def _on_redo(self) -> None:
        self._layer.redo()
        self._set_hint("다시 실행" if self._layer.can_redo() else "더 이상 다시 실행할 작업이 없습니다.")

    def _on_escape(self) -> None:
        """ESC: 현재 도구 선택 해제."""
        self._current_tool_name = ""
        self._canvas.set_tool(None)
        # 모든 툴바 버튼 체크 해제
        for btn in self._toolbar._tool_buttons.values():
            btn.setChecked(False)
        self._set_hint("도구 선택이 해제되었습니다.")

    # ------------------------------------------------------------------
    # 도구 선택
    # ------------------------------------------------------------------

    def _on_tool_selected(self, name: str) -> None:
        self._select_tool_by_name(name)

    def _select_tool_by_name(self, name: str) -> None:
        self._current_tool_name = name
        tool = self._tools.get(name)
        self._canvas.set_tool(tool)
        # toolbar signal을 차단하고 버튼 상태만 갱신 (재귀 방지)
        self._toolbar.blockSignals(True)
        self._toolbar.set_active_tool(name)
        self._toolbar.blockSignals(False)
        self._set_hint(f"{name} 도구 선택됨")

    # ------------------------------------------------------------------
    # 색상 / 두께 변경 → 도구 재생성
    # ------------------------------------------------------------------

    def _on_color_changed(self, color: str) -> None:
        """색상이 변경되면 현재 도구를 새 색상으로 재생성한다."""
        self._tools = self._build_tools_with(color=color)
        if self._current_tool_name:
            self._canvas.set_tool(self._tools[self._current_tool_name])

    def _on_thickness_changed(self, thickness: int) -> None:
        """두께가 변경되면 현재 도구를 새 두께로 재생성한다."""
        self._tools = self._build_tools_with(thickness=thickness)
        if self._current_tool_name:
            self._canvas.set_tool(self._tools[self._current_tool_name])

    def _build_tools_with(
        self,
        color: str | None = None,
        thickness: int | None = None,
    ) -> dict[str, BaseTool]:
        c = color or self._toolbar.current_color()
        t = thickness or self._toolbar.current_thickness()
        return {
            "rect":        RectTool(color=c, thickness=t),
            "arrow":       ArrowTool(color=c, thickness=t),
            "highlighter": HighlighterTool(color=c),
            "blackbox":    BlackboxTool(),
            "blur":        BlurTool(intensity=t),
            "mosaic":      MosaicTool(cell_size=t),
            "text":        TextTool(font_color=c),
        }

    # ------------------------------------------------------------------
    # 상태표시줄
    # ------------------------------------------------------------------

    def _set_hint(self, msg: str) -> None:
        self._hint_label.setText(msg)
