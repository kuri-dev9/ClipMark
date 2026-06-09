"""
tools/mosaic_tool.py
--------------------
모자이크(Mosaic) 마스킹 도구.

역할:
    드래그 영역을 픽셀화하는 Mosaic Annotation을 생성한다.
    실제 픽셀 처리는 ImageEngine이 수행하며, 이 도구는 영역과 셀 크기만 정의한다.

주요 클래스/함수:
    MosaicTool(BaseTool)
        cell_size: int  — 모자이크 셀 크기 px (기본값 10)

의존성:
    tools.base_tool.BaseTool
    models.annotation.Annotation
    engine.annotation_layer.AnnotationLayer
"""

from PySide6.QtCore import QPointF

from clipmark.engine.annotation_layer import AnnotationLayer
from clipmark.models.annotation import Annotation
from clipmark.tools.base_tool import BaseTool


class MosaicTool(BaseTool):

    def __init__(self, cell_size: int = 10) -> None:
        # cell_size를 thickness 필드에 저장 — ImageEngine._draw_mosaic가 이를 참조
        self.cell_size = cell_size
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
            type="mosaic",
            x=x, y=y, w=w, h=h,
            thickness=self.cell_size,
        ))
        self._start = None
