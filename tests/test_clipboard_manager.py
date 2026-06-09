"""
tests/test_clipboard_manager.py
--------------------------------
ClipboardManager 단위 테스트.

역할:
    set_image() 후 get_image() 라운드트립, 클립보드 비어있을 때 None 반환,
    QImage ↔ numpy array 변환 정합성을 검증한다.
    QApplication과 클립보드 접근이 필요하므로 pytest-qt 환경에서 실행한다.

의존성:
    pytest
    pytest-qt
    numpy
    engine.clipboard_manager.ClipboardManager
"""

import numpy as np
import pytest
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication

from clipmark.engine.clipboard_manager import ClipboardManager
from clipmark.engine.image_engine import ImageEngine


@pytest.fixture
def manager(qapp):
    return ClipboardManager()


@pytest.fixture
def engine():
    return ImageEngine()


# ------------------------------------------------------------------
# 빈 클립보드
# ------------------------------------------------------------------

def test_get_image_returns_none_when_clipboard_empty(manager):
    QApplication.clipboard().clear()
    assert manager.get_image() is None


# ------------------------------------------------------------------
# set_image → get_image 왕복
# ------------------------------------------------------------------

def test_set_then_get_returns_qimage(manager):
    arr = np.full((64, 64, 3), 128, dtype=np.uint8)
    manager.set_image(arr)
    result = manager.get_image()
    assert result is not None
    assert not result.isNull()


def test_set_then_get_correct_dimensions(manager):
    arr = np.full((80, 120, 3), 200, dtype=np.uint8)
    manager.set_image(arr)
    result = manager.get_image()
    assert result.width() == 120
    assert result.height() == 80


def test_set_then_get_pixel_roundtrip(manager, engine):
    """set_image 후 get_image로 읽은 픽셀 값이 일치해야 한다."""
    arr = np.zeros((64, 64, 3), dtype=np.uint8)
    arr[10, 20] = [0, 128, 255]   # BGR
    manager.set_image(arr)
    qimage = manager.get_image()
    result = engine.qimage_to_numpy(qimage)
    assert result[10, 20, 0] == 0    # B
    assert result[10, 20, 1] == 128  # G
    assert result[10, 20, 2] == 255  # R


def test_set_image_overwrites_previous(manager):
    """두 번 set_image 호출 시 마지막 이미지만 남는다."""
    arr1 = np.full((64, 64, 3), 10, dtype=np.uint8)
    arr2 = np.full((64, 64, 3), 200, dtype=np.uint8)
    manager.set_image(arr1)
    manager.set_image(arr2)
    result = manager.get_image()
    assert result is not None
    # arr2 이미지이므로 픽셀이 밝아야 함
    converted = ImageEngine().qimage_to_numpy(result)
    assert converted[0, 0, 0] > 100


# ------------------------------------------------------------------
# get_image는 QImage를 반환해야 함
# ------------------------------------------------------------------

def test_get_image_returns_qimage_type(manager):
    arr = np.full((32, 32, 3), 50, dtype=np.uint8)
    manager.set_image(arr)
    result = manager.get_image()
    assert isinstance(result, QImage)
