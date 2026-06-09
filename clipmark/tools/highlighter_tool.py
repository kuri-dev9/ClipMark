"""
tools/highlighter_tool.py
-------------------------
형광펜(Highlighter) 주석 도구.

역할:
    드래그 영역에 반투명 색상 사각형을 덧씌워 강조 효과를 준다.
    opacity는 0.4로 고정되어 원본 내용이 비쳐 보인다.

주요 클래스/함수:
    HighlighterTool(BaseTool)
        color: str      — 강조 색상 (기본값 "#FFFF00", 선택: 초록 "#00FF00", 분홍 "#FF69B4")
        opacity: float  — 불투명도 (고정값 0.4)

의존성:
    tools.base_tool.BaseTool
    models.annotation.Annotation
    engine.annotation_layer.AnnotationLayer
"""

from PySide6.QtCore import QPointF

from clipmark.engine.annotation_layer import AnnotationLayer
from clipmark.models.annotation import Annotation
from clipmark.tools.base_tool import BaseTool

HIGHLIGHTER_OPACITY: float = 0.4


class HighlighterTool(BaseTool):

    def __init__(self, color: str = "#FFFF00") -> None:
        self.color = color
        self.opacity = HIGHLIGHTER_OPACITY
        self._start: QPointF | None = None

    def on_press(self, pos: QPointF, layer: AnnotationLayer) -> None:
        self._start = pos

    def on_move(self, pos: QPointF, layer: AnnotationLayer) -> None:
        pass

    def on_release(self, pos: QPointF, layer: AnnotationLayer) -> None:
        if self._start is None:
            return
        x = int(min(self._start.x(), pos.x()))
        y = int(min(self._start.y(), pos.y()))
        w = int(abs(pos.x() - self._start.x()))
        h = int(abs(pos.y() - self._start.y()))
        if w < 2 and h < 2:
            self._start = None
            return
        layer.add(Annotation(
            type="highlight",
            x=x, y=y, w=w, h=h,
            color=self.color,
            opacity=self.opacity,
        ))
        self._start = None
