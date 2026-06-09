"""
engine/annotation_layer.py
---------------------------
Annotation 객체 리스트와 Undo/Redo 스택 관리.

역할:
    편집 상태의 단일 진실 공급원(Single Source of Truth).
    Annotation 추가·삭제·전체 초기화와 함께
    deepcopy 스냅샷 기반 Undo/Redo를 제공한다.
    상태 변경 시 annotations_changed 시그널을 발행한다.

주요 클래스/함수:
    AnnotationLayer(QObject)
        annotations_changed — Signal: 상태 변경 시 발행 (Canvas가 구독)
        add(annotation: Annotation)     — 추가 (undo 스냅샷 자동 저장)
        undo()                          — 이전 상태 복원
        redo()                          — 취소된 상태 재적용
        clear()                         — 전체 초기화
        get_all() -> list[Annotation]   — 현재 Annotation 리스트 반환
        can_undo() -> bool
        can_redo() -> bool

의존성:
    copy (deepcopy)
    PySide6.QtCore (QObject, Signal)
    models.annotation.Annotation

사용 예시:
    layer = AnnotationLayer()
    layer.annotations_changed.connect(canvas.refresh)
    layer.add(Annotation(type="rect", x=10, y=20, w=100, h=50, color="#FF0000", thickness=2))
    layer.undo()
"""

from copy import deepcopy

from PySide6.QtCore import QObject, Signal

from clipmark.models.annotation import Annotation

MAX_UNDO_STEPS: int = 50


class AnnotationLayer(QObject):
    annotations_changed = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._annotations: list[Annotation] = []
        self._undo_stack: list[list[Annotation]] = []
        self._redo_stack: list[list[Annotation]] = []

    # ------------------------------------------------------------------
    # 공개 API
    # ------------------------------------------------------------------

    def add(self, annotation: Annotation) -> None:
        """Annotation을 추가하고 undo 스냅샷을 저장한다."""
        self._push_undo_snapshot()
        self._redo_stack.clear()
        self._annotations.append(annotation)
        self.annotations_changed.emit()

    def undo(self) -> None:
        """가장 최근 변경을 취소하고 이전 상태로 되돌린다."""
        if not self._undo_stack:
            return
        self._redo_stack.append(deepcopy(self._annotations))
        self._annotations = self._undo_stack.pop()
        self.annotations_changed.emit()

    def redo(self) -> None:
        """취소된 변경을 다시 적용한다."""
        if not self._redo_stack:
            return
        self._undo_stack.append(deepcopy(self._annotations))
        self._annotations = self._redo_stack.pop()
        self.annotations_changed.emit()

    def clear(self) -> None:
        """모든 Annotation을 제거한다. Undo/Redo 스택도 함께 초기화한다."""
        self._push_undo_snapshot()
        self._redo_stack.clear()
        self._annotations.clear()
        self.annotations_changed.emit()

    def get_all(self) -> list[Annotation]:
        """현재 Annotation 리스트의 얕은 복사본을 반환한다."""
        return list(self._annotations)

    def can_undo(self) -> bool:
        return bool(self._undo_stack)

    def can_redo(self) -> bool:
        return bool(self._redo_stack)

    # ------------------------------------------------------------------
    # 내부 헬퍼
    # ------------------------------------------------------------------

    def _push_undo_snapshot(self) -> None:
        """현재 상태를 undo 스택에 저장한다. 50단계 초과 시 가장 오래된 항목을 제거한다."""
        self._undo_stack.append(deepcopy(self._annotations))
        if len(self._undo_stack) > MAX_UNDO_STEPS:
            self._undo_stack.pop(0)
