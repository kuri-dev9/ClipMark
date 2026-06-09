"""
tools/blackbox_tool.py
----------------------
검정 박스(Black Box) 마스킹 도구.

역할:
    드래그 영역을 완전한 검정 박스로 덮어 민감정보를 차단한다.
    색상은 #000000 고정이며 사용자가 변경할 수 없다.

주요 클래스/함수:
    BlackboxTool(BaseTool)
        color: str  — "#000000" (고정)

의존성:
    tools.base_tool.BaseTool
    models.annotation.Annotation
    engine.annotation_layer.AnnotationLayer
"""

from PySide6.QtCore import QPointF

from clipmark.engine.annotation_layer import AnnotationLayer
from clipmark.models.annotation import Annotation
from clipmark.tools.base_tool import BaseTool


class BlackboxTool(BaseTool):

    color: str = "#000000"  # 고정값, 인스턴스에서 변경 불가

    def __init__(self) -> None:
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
            type="blackbox",
            x=x, y=y, w=w, h=h,
            color=self.color,
        ))
        self._start = None
