"""
engine/image_engine.py
----------------------
OpenCV 기반 이미지 렌더링 엔진.

역할:
    원본 이미지(numpy array) 위에 Annotation 리스트를 순서대로 적용하여
    최종 출력 이미지를 생성한다. 원본은 절대 수정하지 않고 복사본에 작업한다.
    Blur, Mosaic 등 픽셀 처리 도구의 실제 연산을 담당한다.

주요 클래스/함수:
    ImageEngine
        render(original: np.ndarray, annotations: list[Annotation]) -> np.ndarray
            — 병합된 최종 이미지 반환
        apply_blur(image, x, y, w, h, intensity=15) -> np.ndarray
            — GaussianBlur 적용 (kernel: intensity × intensity)
        apply_mosaic(image, x, y, w, h, cell_size=10) -> np.ndarray
            — 픽셀화 처리
        qimage_to_numpy(qimage: QImage) -> np.ndarray
        numpy_to_qimage(array: np.ndarray) -> QImage

의존성:
    cv2 (opencv-python)
    numpy
    PySide6.QtGui (QImage)
    models.annotation.Annotation

사용 예시:
    engine = ImageEngine()
    result = engine.render(original_np, layer.get_all())
    qimage = engine.numpy_to_qimage(result)
"""

import cv2
import numpy as np
from PySide6.QtGui import QColor, QImage

from clipmark.models.annotation import Annotation


class ImageEngine:

    # ------------------------------------------------------------------
    # 메인 렌더링
    # ------------------------------------------------------------------

    def render(
        self, original: np.ndarray, annotations: list[Annotation]
    ) -> np.ndarray:
        """원본 복사본 위에 annotations를 순서대로 적용한 최종 이미지를 반환한다."""
        canvas = original.copy()
        for ann in annotations:
            canvas = self._apply(canvas, ann)
        return canvas

    # ------------------------------------------------------------------
    # 픽셀 처리 도구
    # ------------------------------------------------------------------

    def apply_blur(
        self,
        image: np.ndarray,
        x: int,
        y: int,
        w: int,
        h: int,
        intensity: int = 15,
    ) -> np.ndarray:
        """지정 영역에 GaussianBlur를 적용한다. intensity는 홀수로 보정된다."""
        x1, y1, x2, y2 = self._clamp_region(image, x, y, w, h)
        if x2 <= x1 or y2 <= y1:
            return image
        k = intensity if intensity % 2 == 1 else intensity + 1
        roi = image[y1:y2, x1:x2]
        image[y1:y2, x1:x2] = cv2.GaussianBlur(roi, (k, k), 0)
        return image

    def apply_mosaic(
        self,
        image: np.ndarray,
        x: int,
        y: int,
        w: int,
        h: int,
        cell_size: int = 10,
    ) -> np.ndarray:
        """지정 영역을 cell_size 단위로 다운샘플 후 업샘플하여 픽셀화한다."""
        x1, y1, x2, y2 = self._clamp_region(image, x, y, w, h)
        rw, rh = x2 - x1, y2 - y1
        if rw <= 0 or rh <= 0:
            return image
        cell = max(1, cell_size)
        small = cv2.resize(
            image[y1:y2, x1:x2],
            (max(1, rw // cell), max(1, rh // cell)),
            interpolation=cv2.INTER_LINEAR,
        )
        image[y1:y2, x1:x2] = cv2.resize(
            small, (rw, rh), interpolation=cv2.INTER_NEAREST
        )
        return image

    # ------------------------------------------------------------------
    # QImage ↔ numpy 변환
    # ------------------------------------------------------------------

    def qimage_to_numpy(self, qimage: QImage) -> np.ndarray:
        """QImage(Format_RGB888 또는 Format_ARGB32)를 BGR numpy array로 변환한다."""
        qimage = qimage.convertToFormat(QImage.Format.Format_RGB888)
        width, height = qimage.width(), qimage.height()
        ptr = qimage.bits()
        arr = np.frombuffer(ptr, dtype=np.uint8).reshape((height, width, 3)).copy()
        return cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)

    def numpy_to_qimage(self, array: np.ndarray) -> QImage:
        """BGR numpy array를 QImage(Format_RGB888)로 변환한다."""
        rgb = cv2.cvtColor(array, cv2.COLOR_BGR2RGB)
        height, width, channels = rgb.shape
        bytes_per_line = channels * width
        return QImage(
            rgb.tobytes(), width, height, bytes_per_line, QImage.Format.Format_RGB888
        )

    # ------------------------------------------------------------------
    # 내부 헬퍼
    # ------------------------------------------------------------------

    def _apply(self, canvas: np.ndarray, ann: Annotation) -> np.ndarray:
        """Annotation 타입에 따라 캔버스에 드로잉/처리를 적용한다."""
        dispatch = {
            "rect": self._draw_rect,
            "arrow": self._draw_arrow,
            "highlight": self._draw_highlight,
            "blackbox": self._draw_blackbox,
            "blur": self._draw_blur,
            "mosaic": self._draw_mosaic,
            "text": self._draw_text,
        }
        fn = dispatch.get(ann.type)
        if fn is not None:
            canvas = fn(canvas, ann)
        return canvas

    def _hex_to_bgr(self, hex_color: str) -> tuple[int, int, int]:
        """'#RRGGBB' 문자열을 OpenCV BGR 튜플로 변환한다."""
        c = QColor(hex_color)
        return (c.blue(), c.green(), c.red())

    def _clamp_region(
        self, image: np.ndarray, x: int, y: int, w: int, h: int
    ) -> tuple[int, int, int, int]:
        """이미지 경계를 벗어나지 않도록 좌표를 클램핑한다."""
        img_h, img_w = image.shape[:2]
        x1 = max(0, x)
        y1 = max(0, y)
        x2 = min(img_w, x + w)
        y2 = min(img_h, y + h)
        return x1, y1, x2, y2

    def _draw_rect(self, canvas: np.ndarray, ann: Annotation) -> np.ndarray:
        color = self._hex_to_bgr(ann.color or "#FF0000")
        thickness = ann.thickness or 2
        cv2.rectangle(canvas, (ann.x, ann.y), (ann.x + ann.w, ann.y + ann.h), color, thickness)
        return canvas

    def _draw_arrow(self, canvas: np.ndarray, ann: Annotation) -> np.ndarray:
        color = self._hex_to_bgr(ann.color or "#FF0000")
        thickness = ann.thickness or 2
        # (x, y) → (x+w, y+h) 방향으로 화살표 그리기
        cv2.arrowedLine(
            canvas,
            (ann.x, ann.y),
            (ann.x + ann.w, ann.y + ann.h),
            color,
            thickness,
            tipLength=0.3,
        )
        return canvas

    def _draw_highlight(self, canvas: np.ndarray, ann: Annotation) -> np.ndarray:
        color = self._hex_to_bgr(ann.color or "#FFFF00")
        opacity = ann.opacity  # 기본 0.4
        x1, y1, x2, y2 = self._clamp_region(canvas, ann.x, ann.y, ann.w, ann.h)
        if x2 <= x1 or y2 <= y1:
            return canvas
        overlay = canvas.copy()
        cv2.rectangle(overlay, (x1, y1), (x2, y2), color, -1)
        cv2.addWeighted(overlay, opacity, canvas, 1 - opacity, 0, canvas)
        return canvas

    def _draw_blackbox(self, canvas: np.ndarray, ann: Annotation) -> np.ndarray:
        cv2.rectangle(
            canvas,
            (ann.x, ann.y),
            (ann.x + ann.w, ann.y + ann.h),
            (0, 0, 0),
            -1,  # filled
        )
        return canvas

    def _draw_blur(self, canvas: np.ndarray, ann: Annotation) -> np.ndarray:
        intensity = ann.thickness or 15
        return self.apply_blur(canvas, ann.x, ann.y, ann.w, ann.h, intensity)

    def _draw_mosaic(self, canvas: np.ndarray, ann: Annotation) -> np.ndarray:
        cell_size = ann.thickness or 10
        return self.apply_mosaic(canvas, ann.x, ann.y, ann.w, ann.h, cell_size)

    def _draw_text(self, canvas: np.ndarray, ann: Annotation) -> np.ndarray:
        if not ann.text:
            return canvas
        color = self._hex_to_bgr(ann.font_color or "#FF0000")
        font_scale = (ann.font_size or 16) / 16.0
        cv2.putText(
            canvas,
            ann.text,
            (ann.x, ann.y),
            cv2.FONT_HERSHEY_SIMPLEX,
            font_scale,
            color,
            2,
            cv2.LINE_AA,
        )
        return canvas
