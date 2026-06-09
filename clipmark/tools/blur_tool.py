"""
tools/blur_tool.py
------------------
블러(Blur) 마스킹 도구.

역할:
    드래그 영역에 GaussianBlur를 적용하는 Blur Annotation을 생성한다.
    실제 픽셀 처리는 ImageEngine이 수행하며, 이 도구는 영역과 강도만 정의한다.

주요 클래스/함수:
    BlurTool(BaseTool)
        intensity: int  — GaussianBlur 커널 크기 (기본값 15, 홀수여야 함)

의존성:
    tools.base_tool.BaseTool
    models.annotation.Annotation
    engine.annotation_layer.AnnotationLayer
"""

from PySide6.QtCore import QPointF

from clipmark.engine.annotation_layer import AnnotationLayer
from clipmark.models.annotation import Annotation
from clipmark.tools.base_tool import BaseTool


class BlurTool(BaseTool):

    def __init__(self, intensity: int = 15) -> None:
        # intensity를 thickness 필드에 저장 — ImageEngine._draw_blur가 이를 참조
        self.intensity = intensity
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
            type="blur",
            x=x, y=y, w=w, h=h,
            thickness=self.intensity,
        ))
        self._start = None
