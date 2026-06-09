"""
tools/rect_tool.py
------------------
사각형(Rectangle) 주석 도구.

역할:
    마우스 드래그 시작점과 끝점을 기반으로 Rectangle Annotation을 생성한다.
    드래그 중에는 임시 프리뷰 사각형을 캔버스에 표시하고,
    on_release 시 AnnotationLayer에 최종 추가한다.

주요 클래스/함수:
    RectTool(BaseTool)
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


class RectTool(BaseTool):

    def __init__(self, color: str = "#FF0000", thickness: int = 2) -> None:
        self.color = color
        self.thickness = thickness
        self._start: QPointF | None = None

    def on_press(self, pos: QPointF, layer: AnnotationLayer) -> None:
        self._start = pos

    def on_move(self, pos: QPointF, layer: AnnotationLayer) -> None:
        # 프리뷰는 Canvas가 _start와 현재 pos로 직접 그린다.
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
            type="rect",
            x=x, y=y, w=w, h=h,
            color=self.color,
            thickness=self.thickness,
        ))
        self._start = None
