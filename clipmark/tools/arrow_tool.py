"""
tools/arrow_tool.py
-------------------
화살표(Arrow) 주석 도구.

역할:
    마우스 드래그 시작점(꼬리)과 끝점(머리)을 기반으로 Arrow Annotation을 생성한다.
    arrowhead는 끝점 방향으로 자동 계산된다.

주요 클래스/함수:
    ArrowTool(BaseTool)
        color: str      — 선 색상 (기본값 "#FF0000")
        thickness: int  — 선 두께 (기본값 2)

의존성:
    tools.base_tool.BaseTool
    models.annotation.Annotation
    engine.annotation_layer.AnnotationLayer
"""

from PySide6.QtCore import QPointF

from clipmark.engine.annotation_layer import AnnotationLayer
from clipmark.models.annotation import Annotation
from clipmark.tools.base_tool import BaseTool


class ArrowTool(BaseTool):

    def __init__(self, color: str = "#FF0000", thickness: int = 2) -> None:
        self.color = color
        self.thickness = thickness
        self._start: QPointF | None = None

    def on_press(self, pos: QPointF, layer: AnnotationLayer) -> None:
        self._start = pos

    def on_move(self, pos: QPointF, layer: AnnotationLayer) -> None:
        pass

    def on_release(self, pos: QPointF, layer: AnnotationLayer) -> None:
        if self._start is None:
            return
        dx = int(pos.x() - self._start.x())
        dy = int(pos.y() - self._start.y())
        if abs(dx) < 2 and abs(dy) < 2:
            self._start = None
            return
        # x,y = 꼬리(시작점),  w,h = 방향 벡터 (머리 = x+w, y+h)
        layer.add(Annotation(
            type="arrow",
            x=int(self._start.x()),
            y=int(self._start.y()),
            w=dx,
            h=dy,
            color=self.color,
            thickness=self.thickness,
        ))
        self._start = None
