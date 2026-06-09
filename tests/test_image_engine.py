"""
tests/test_image_engine.py
--------------------------
ImageEngine 단위 테스트.

역할:
    render(), apply_blur(), apply_mosaic(), qimage_to_numpy(), numpy_to_qimage()
    의 입출력 정확성과 원본 불변성을 검증한다.

의존성:
    pytest
    numpy
    cv2
    engine.image_engine.ImageEngine
    models.annotation.Annotation
"""

import numpy as np
import pytest

from clipmark.engine.image_engine import ImageEngine
from clipmark.models.annotation import Annotation


@pytest.fixture
def engine():
    return ImageEngine()


@pytest.fixture
def white_image():
    """100×100 흰색 BGR 이미지."""
    return np.full((100, 100, 3), 255, dtype=np.uint8)


# ------------------------------------------------------------------
# qimage ↔ numpy 왕복 변환
# ------------------------------------------------------------------

def test_numpy_to_qimage_shape(engine, white_image):
    qimage = engine.numpy_to_qimage(white_image)
    assert qimage.width() == 100
    assert qimage.height() == 100
    assert not qimage.isNull()


def test_roundtrip_shape(engine, white_image):
    qimage = engine.numpy_to_qimage(white_image)
    result = engine.qimage_to_numpy(qimage)
    assert result.shape == white_image.shape


def test_roundtrip_pixel_values(engine):
    arr = np.zeros((64, 64, 3), dtype=np.uint8)
    arr[10, 20] = [0, 128, 255]   # BGR
    qimage = engine.numpy_to_qimage(arr)
    result = engine.qimage_to_numpy(qimage)
    assert result[10, 20, 0] == 0    # B
    assert result[10, 20, 1] == 128  # G
    assert result[10, 20, 2] == 255  # R


def test_roundtrip_does_not_modify_original(engine, white_image):
    original_copy = white_image.copy()
    engine.numpy_to_qimage(white_image)
    assert np.array_equal(white_image, original_copy)


# ------------------------------------------------------------------
# render — 원본 불변성
# ------------------------------------------------------------------

def test_render_does_not_modify_original(engine, white_image):
    original_copy = white_image.copy()
    anns = [Annotation(type="rect", x=10, y=10, w=40, h=30, color="#FF0000", thickness=2)]
    engine.render(white_image, anns)
    assert np.array_equal(white_image, original_copy)


def test_render_output_shape(engine, white_image):
    result = engine.render(white_image, [])
    assert result.shape == white_image.shape


def test_render_empty_annotations_returns_copy(engine, white_image):
    result = engine.render(white_image, [])
    assert np.array_equal(result, white_image)
    assert result is not white_image  # 복사본이어야 함


# ------------------------------------------------------------------
# render — 각 annotation 타입
# ------------------------------------------------------------------

def test_render_rect(engine, white_image):
    ann = Annotation(type="rect", x=10, y=10, w=50, h=30, color="#FF0000", thickness=2)
    result = engine.render(white_image, [ann])
    # 사각형 테두리 선이 그려졌으면 픽셀 값이 변해야 함
    assert not np.array_equal(result, white_image)


def test_render_blackbox_fills_region(engine, white_image):
    ann = Annotation(type="blackbox", x=20, y=20, w=40, h=30)
    result = engine.render(white_image, [ann])
    roi = result[20:50, 20:60]
    assert np.all(roi == 0)


def test_render_highlight_blends(engine, white_image):
    """형광펜은 완전히 덮지 않아 원본 값이 남아야 한다."""
    ann = Annotation(type="highlight", x=0, y=0, w=100, h=100,
                     color="#FFFF00", opacity=0.4)
    result = engine.render(white_image, [ann])
    # 흰색(255,255,255) + 노랑(0,255,255 in BGR) 블렌딩 → B 채널이 255보다 작아야 함
    assert result[50, 50, 0] < 255


def test_render_text(engine, white_image):
    ann = Annotation(type="text", x=10, y=50, w=0, h=0,
                     text="Hi", font_size=16, font_color="#000000")
    result = engine.render(white_image, [ann])
    assert not np.array_equal(result, white_image)


def test_render_multiple_annotations_order(engine):
    """나중 annotation이 앞 annotation 위에 그려진다."""
    img = np.full((100, 100, 3), 255, dtype=np.uint8)
    ann1 = Annotation(type="blackbox", x=0, y=0, w=100, h=100)   # 전체 검정
    ann2 = Annotation(type="rect", x=10, y=10, w=80, h=80,
                      color="#FF0000", thickness=3)               # 빨간 테두리
    result = engine.render(img, [ann1, ann2])
    # 테두리 위치 픽셀은 빨간색(BGR: 0,0,255)이어야 함
    assert result[10, 10, 2] > 200  # R 채널


# ------------------------------------------------------------------
# apply_blur
# ------------------------------------------------------------------

def test_apply_blur_no_exception(engine, white_image):
    engine.apply_blur(white_image, 10, 10, 40, 40, intensity=15)


def test_apply_blur_even_intensity_corrected(engine, white_image):
    # 짝수 커널도 예외 없이 처리
    engine.apply_blur(white_image, 10, 10, 40, 40, intensity=14)


def test_apply_blur_modifies_region(engine):
    """블러 적용 후 흑백 경계 픽셀은 중간값으로 변해야 한다."""
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    img[40:60, 40:60] = 255  # 밝은 영역 (주변은 검정)
    # 경계 픽셀(40,40)은 블러 전 255, 블러 후 주변 검정의 영향으로 달라져야 함
    original_edge = img[40, 40].copy()
    engine.apply_blur(img, 30, 30, 40, 40, intensity=15)
    assert not np.array_equal(img[40, 40], original_edge)


def test_apply_blur_out_of_bounds_does_not_raise(engine, white_image):
    """이미지 경계를 벗어난 좌표도 예외 없이 처리한다."""
    engine.apply_blur(white_image, -10, -10, 200, 200, intensity=15)


# ------------------------------------------------------------------
# apply_mosaic
# ------------------------------------------------------------------

def test_apply_mosaic_no_exception(engine, white_image):
    engine.apply_mosaic(white_image, 10, 10, 40, 40, cell_size=10)


def test_apply_mosaic_modifies_region(engine):
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    # 픽셀마다 다른 값 설정
    for i in range(100):
        for j in range(100):
            img[i, j] = [i % 256, j % 256, (i + j) % 256]
    original_roi = img[20:60, 20:60].copy()
    engine.apply_mosaic(img, 20, 20, 40, 40, cell_size=10)
    assert not np.array_equal(img[20:60, 20:60], original_roi)


def test_apply_mosaic_out_of_bounds_does_not_raise(engine, white_image):
    engine.apply_mosaic(white_image, -5, -5, 200, 200, cell_size=10)
