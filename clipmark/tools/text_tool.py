"""
tools/text_tool.py
------------------
텍스트(Text) 주석 도구.

역할:
    캔버스 클릭 위치에 텍스트 입력 다이얼로그를 표시하고,
    입력된 내용으로 Text Annotation을 생성한다.
    마지막 사용 폰트·크기·색상을 세션 내 기억하여 기본값으로 제공한다.

주요 클래스/함수:
    TextTool(BaseTool)
        font_family: str    — 폰트명 (기본값: 시스템 기본 폰트)
        font_size: int      — 크기 px (기본값 16)
        font_color: str     — 색상 hex (기본값 "#FF0000")

의존성:
    tools.base_tool.BaseTool
    models.annotation.Annotation
    engine.annotation_layer.AnnotationLayer
    PySide6.QtWidgets (QInputDialog)
"""

from PySide6.QtCore import QPointF
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication, QInputDialog

from clipmark.engine.annotation_layer import AnnotationLayer
from clipmark.models.annotation import Annotation
from clipmark.tools.base_tool import BaseTool


def _system_default_font() -> str:
    return QApplication.font().family()


class TextTool(BaseTool):

    def __init__(
        self,
        font_size: int = 16,
        font_color: str = "#FF0000",
        font_family: str | None = None,
    ) -> None:
        self.font_size = font_size
        self.font_color = font_color
        # font_family가 지정되지 않으면 런타임에 시스템 폰트로 결정
        self._font_family = font_family

    @property
    def font_family(self) -> str:
        return self._font_family or _system_default_font()

    def on_press(self, pos: QPointF, layer: AnnotationLayer) -> None:
        text, ok = QInputDialog.getText(
            None,
            "텍스트 입력",
            "내용:",
        )
        if not ok or not text.strip():
            return
        layer.add(Annotation(
            type="text",
            x=int(pos.x()),
            y=int(pos.y()),
            w=0,
            h=0,
            text=text,
            font_size=self.font_size,
            font_color=self.font_color,
        ))
        # 마지막 사용 폰트 크기·색상 기억 (이미 self에 반영되어 있음)

    def on_move(self, pos: QPointF, layer: AnnotationLayer) -> None:
        pass

    def on_release(self, pos: QPointF, layer: AnnotationLayer) -> None:
        pass
