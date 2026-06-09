"""
tools/base_tool.py
------------------
모든 편집 도구의 추상 베이스 클래스.

역할:
    마우스 이벤트 인터페이스(on_press, on_move, on_release)를 정의하여
    Canvas가 Tool 종류에 무관하게 동일한 방식으로 호출할 수 있도록 한다.

주요 클래스/함수:
    BaseTool(ABC)
        on_press(pos: QPointF, layer: AnnotationLayer)   — 마우스 버튼 누름
        on_move(pos: QPointF, layer: AnnotationLayer)    — 마우스 이동 (드래그)
        on_release(pos: QPointF, layer: AnnotationLayer) — 마우스 버튼 해제

의존성:
    abc
    PySide6.QtCore.QPointF
    engine.annotation_layer.AnnotationLayer
"""

from abc import ABC, abstractmethod

from PySide6.QtCore import QPointF

from clipmark.engine.annotation_layer import AnnotationLayer


class BaseTool(ABC):

    @abstractmethod
    def on_press(self, pos: QPointF, layer: AnnotationLayer) -> None:
        """마우스 버튼이 눌렸을 때 호출된다."""

    @abstractmethod
    def on_move(self, pos: QPointF, layer: AnnotationLayer) -> None:
        """마우스가 드래그 중일 때 호출된다."""

    @abstractmethod
    def on_release(self, pos: QPointF, layer: AnnotationLayer) -> None:
        """마우스 버튼이 해제됐을 때 Annotation을 확정하여 layer에 추가한다."""
