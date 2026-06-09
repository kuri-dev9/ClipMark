"""
ui/canvas.py
------------
QGraphicsScene 기반 편집 캔버스.

역할:
    원본 이미지를 배경으로 표시하고, 마우스 이벤트를 수신하여
    현재 활성 Tool에 위임한다. AnnotationLayer 변경 시 미리보기를 갱신한다.

주요 클래스/함수:
    Canvas(QGraphicsView)
        set_image(image: QImage)    — 새 이미지 로드 및 씬 초기화
        set_tool(tool: BaseTool)    — 활성 도구 변경
        refresh()                   — AnnotationLayer 기반 미리보기 갱신
        mousePressEvent(event)
        mouseMoveEvent(event)
        mouseReleaseEvent(event)

의존성:
    PySide6.QtWidgets
    PySide6.QtGui
    engine.annotation_layer.AnnotationLayer
    engine.image_engine.ImageEngine
    tools.base_tool.BaseTool

사용 예시:
    canvas = Canvas(annotation_layer, image_engine)
    canvas.set_image(qimage)
    canvas.set_tool(RectTool())
"""

from __future__ import annotations

import numpy as np
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPen, QPixmap
from PySide6.QtWidgets import (
    QGraphicsLineItem,
    QGraphicsPixmapItem,
    QGraphicsRectItem,
    QGraphicsScene,
    QGraphicsView,
)

from clipmark.engine.annotation_layer import AnnotationLayer
from clipmark.engine.image_engine import ImageEngine
from clipmark.tools.base_tool import BaseTool

# 드래그 프리뷰 스타일
_PREVIEW_PEN = QPen(QColor("#FF0000"), 1, Qt.PenStyle.DashLine)
_PREVIEW_PEN_ARROW = QPen(QColor("#FF0000"), 2, Qt.PenStyle.SolidLine)


class Canvas(QGraphicsView):

    def __init__(
        self,
        layer: AnnotationLayer,
        engine: ImageEngine,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self._layer = layer
        self._engine = engine
        self._original_np: np.ndarray | None = None
        self._current_tool: BaseTool | None = None
        self._press_pos: QPointF | None = None
        self._preview_item: QGraphicsRectItem | QGraphicsLineItem | None = None

        self._scene = QGraphicsScene(self)
        self._bg_item: QGraphicsPixmapItem | None = None
        self.setScene(self._scene)
        self.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

        self._layer.annotations_changed.connect(self.refresh)

    # ------------------------------------------------------------------
    # 공개 API
    # ------------------------------------------------------------------

    def set_image(self, image: QImage) -> None:
        """새 이미지를 로드하고 씬을 초기화한다."""
        self._original_np = self._engine.qimage_to_numpy(image)
        self._scene.clear()
        self._bg_item = None
        self._preview_item = None
        pixmap = QPixmap.fromImage(image)
        self._bg_item = self._scene.addPixmap(pixmap)
        self._scene.setSceneRect(QRectF(pixmap.rect()))
        self.fitInView(self._scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)

    def set_tool(self, tool: BaseTool | None) -> None:
        """활성 도구를 교체한다. None이면 도구 선택이 해제된다."""
        self._current_tool = tool
        self._remove_preview()

    def refresh(self) -> None:
        """AnnotationLayer 상태로 캔버스 미리보기를 갱신한다."""
        if self._original_np is None or self._bg_item is None:
            return
        rendered = self._engine.render(self._original_np, self._layer.get_all())
        qimage = self._engine.numpy_to_qimage(rendered)
        self._bg_item.setPixmap(QPixmap.fromImage(qimage))

    # ------------------------------------------------------------------
    # 마우스 이벤트
    # ------------------------------------------------------------------

    def mousePressEvent(self, event) -> None:
        if self._current_tool is None or self._original_np is None:
            super().mousePressEvent(event)
            return
        if event.button() != Qt.MouseButton.LeftButton:
            super().mousePressEvent(event)
            return

        pos = self.mapToScene(event.position().toPoint())
        self._press_pos = pos
        self._current_tool.on_press(pos, self._layer)
        self._init_preview(pos)

    def mouseMoveEvent(self, event) -> None:
        if self._current_tool is None or self._press_pos is None:
            super().mouseMoveEvent(event)
            return

        pos = self.mapToScene(event.position().toPoint())
        self._current_tool.on_move(pos, self._layer)
        self._update_preview(self._press_pos, pos)

    def mouseReleaseEvent(self, event) -> None:
        if self._current_tool is None or self._press_pos is None:
            super().mouseReleaseEvent(event)
            return
        if event.button() != Qt.MouseButton.LeftButton:
            super().mouseReleaseEvent(event)
            return

        pos = self.mapToScene(event.position().toPoint())
        self._remove_preview()
        self._current_tool.on_release(pos, self._layer)
        self._press_pos = None

    # ------------------------------------------------------------------
    # 드래그 프리뷰 헬퍼
    # ------------------------------------------------------------------

    def _init_preview(self, pos: QPointF) -> None:
        """도구 종류에 맞는 프리뷰 아이템을 씬에 추가한다."""
        self._remove_preview()
        if self._current_tool is None:
            return
        tool_type = type(self._current_tool).__name__

        if tool_type == "ArrowTool":
            item = QGraphicsLineItem(pos.x(), pos.y(), pos.x(), pos.y())
            item.setPen(_PREVIEW_PEN_ARROW)
            self._scene.addItem(item)
            self._preview_item = item
        elif tool_type in ("RectTool", "HighlighterTool", "BlackboxTool",
                           "BlurTool", "MosaicTool"):
            item = QGraphicsRectItem(QRectF(pos, pos))
            item.setPen(_PREVIEW_PEN)
            item.setBrush(Qt.BrushStyle.NoBrush)
            self._scene.addItem(item)
            self._preview_item = item
        # TextTool은 on_press에서 다이얼로그가 즉시 열리므로 프리뷰 없음

    def _update_preview(self, start: QPointF, current: QPointF) -> None:
        """마우스 이동에 따라 프리뷰 아이템의 크기/위치를 갱신한다."""
        if self._preview_item is None:
            return
        if isinstance(self._preview_item, QGraphicsLineItem):
            self._preview_item.setLine(
                start.x(), start.y(), current.x(), current.y()
            )
        elif isinstance(self._preview_item, QGraphicsRectItem):
            rect = QRectF(start, current).normalized()
            self._preview_item.setRect(rect)

    def _remove_preview(self) -> None:
        """씬에서 프리뷰 아이템을 제거한다."""
        if self._preview_item is not None:
            self._scene.removeItem(self._preview_item)
            self._preview_item = None
