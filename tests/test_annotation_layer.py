"""
tests/test_annotation_layer.py
-------------------------------
AnnotationLayer 단위 테스트.

역할:
    add(), undo(), redo(), clear() 동작 및 스냅샷 격리를 검증한다.
    QObject 의존성으로 인해 QApplication 픽스처가 필요하다 (pytest-qt 사용).

의존성:
    pytest
    pytest-qt
    engine.annotation_layer.AnnotationLayer
    models.annotation.Annotation
"""

import pytest

from clipmark.engine.annotation_layer import AnnotationLayer, MAX_UNDO_STEPS
from clipmark.models.annotation import Annotation


def _rect(i: int = 0) -> Annotation:
    return Annotation(type="rect", x=i, y=0, w=10, h=10, color="#FF0000", thickness=2)


@pytest.fixture
def layer(qapp):
    return AnnotationLayer()


# ------------------------------------------------------------------
# add
# ------------------------------------------------------------------

def test_add_increases_length(layer):
    layer.add(_rect(1))
    layer.add(_rect(2))
    assert len(layer.get_all()) == 2


def test_add_stores_correct_annotation(layer):
    ann = _rect(42)
    layer.add(ann)
    result = layer.get_all()[0]
    assert result.type == "rect"
    assert result.x == 42


def test_add_enables_undo(layer):
    assert not layer.can_undo()
    layer.add(_rect())
    assert layer.can_undo()


def test_add_clears_redo_stack(layer):
    layer.add(_rect(1))
    layer.undo()
    assert layer.can_redo()
    layer.add(_rect(2))
    assert not layer.can_redo()


# ------------------------------------------------------------------
# undo
# ------------------------------------------------------------------

def test_undo_restores_previous_state(layer):
    layer.add(_rect(1))
    layer.add(_rect(2))
    layer.undo()
    assert len(layer.get_all()) == 1
    assert layer.get_all()[0].x == 1


def test_undo_to_empty(layer):
    layer.add(_rect())
    layer.undo()
    assert len(layer.get_all()) == 0


def test_undo_when_empty_does_nothing(layer):
    layer.undo()  # 예외 없이 실행되어야 함
    assert len(layer.get_all()) == 0


def test_undo_enables_redo(layer):
    layer.add(_rect())
    layer.undo()
    assert layer.can_redo()


# ------------------------------------------------------------------
# redo
# ------------------------------------------------------------------

def test_redo_restores_undone_state(layer):
    layer.add(_rect(1))
    layer.undo()
    layer.redo()
    assert len(layer.get_all()) == 1
    assert layer.get_all()[0].x == 1


def test_redo_when_nothing_to_redo_does_nothing(layer):
    layer.add(_rect())
    layer.redo()  # redo 스택 없음 — 예외 없이 실행
    assert len(layer.get_all()) == 1


def test_multiple_undo_redo_cycles(layer):
    layer.add(_rect(1))
    layer.add(_rect(2))
    layer.add(_rect(3))
    layer.undo()
    layer.undo()
    assert len(layer.get_all()) == 1
    layer.redo()
    assert len(layer.get_all()) == 2
    layer.redo()
    assert len(layer.get_all()) == 3


# ------------------------------------------------------------------
# clear
# ------------------------------------------------------------------

def test_clear_removes_all_annotations(layer):
    layer.add(_rect(1))
    layer.add(_rect(2))
    layer.clear()
    assert len(layer.get_all()) == 0


def test_clear_is_undoable(layer):
    layer.add(_rect())
    layer.clear()
    assert layer.can_undo()
    layer.undo()
    assert len(layer.get_all()) == 1


# ------------------------------------------------------------------
# get_all 격리
# ------------------------------------------------------------------

def test_get_all_returns_copy(layer):
    layer.add(_rect(1))
    copy = layer.get_all()
    copy.clear()
    assert len(layer.get_all()) == 1


def test_undo_snapshot_is_isolated(layer):
    """undo 후 복원된 상태가 현재 상태 변경에 영향받지 않음을 검증한다."""
    layer.add(_rect(1))
    layer.add(_rect(2))
    layer.undo()
    # undo 복원 시점의 리스트를 별도 보관
    state_after_undo = layer.get_all()
    layer.add(_rect(99))
    # 복원된 스냅샷은 변경되지 않아야 함
    assert len(state_after_undo) == 1
    assert state_after_undo[0].x == 1


# ------------------------------------------------------------------
# undo 스택 상한 (50단계)
# ------------------------------------------------------------------

def test_undo_stack_limit(layer):
    for i in range(MAX_UNDO_STEPS + 5):
        layer.add(_rect(i))
    assert len(layer._undo_stack) == MAX_UNDO_STEPS


def test_undo_stack_limit_drops_oldest(layer):
    """상한 초과 시 가장 오래된 스냅샷(빈 상태)이 제거되고 그 다음이 최초가 된다."""
    for i in range(MAX_UNDO_STEPS + 1):
        layer.add(_rect(i))
    # add(0) 시 저장된 스냅샷 [] 이 제거되고, add(1) 시 저장된 [rect(0)] 이 최초가 됨
    oldest_snapshot = layer._undo_stack[0]
    assert len(oldest_snapshot) == 1
    assert oldest_snapshot[0].x == 0


# ------------------------------------------------------------------
# signal
# ------------------------------------------------------------------

def test_annotations_changed_signal_on_add(layer, qtbot):
    with qtbot.waitSignal(layer.annotations_changed, timeout=500):
        layer.add(_rect())


def test_annotations_changed_signal_on_undo(layer, qtbot):
    layer.add(_rect())
    with qtbot.waitSignal(layer.annotations_changed, timeout=500):
        layer.undo()


def test_annotations_changed_signal_on_redo(layer, qtbot):
    layer.add(_rect())
    layer.undo()
    with qtbot.waitSignal(layer.annotations_changed, timeout=500):
        layer.redo()


def test_annotations_changed_signal_on_clear(layer, qtbot):
    layer.add(_rect())
    with qtbot.waitSignal(layer.annotations_changed, timeout=500):
        layer.clear()
