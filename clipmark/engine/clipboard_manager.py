"""
engine/clipboard_manager.py
----------------------------
Qt Clipboard API 기반 이미지 읽기/쓰기.

역할:
    시스템 클립보드에서 이미지를 읽거나,
    편집 완료된 이미지를 클립보드에 저장한다.
    클립보드에 이미지가 없을 경우 None을 반환한다.

주요 클래스/함수:
    ClipboardManager
        get_image() -> QImage | None
            — 클립보드에서 이미지를 읽어 반환. 없으면 None.
        set_image(image: np.ndarray) -> None
            — numpy array를 QImage로 변환 후 클립보드에 저장.

의존성:
    PySide6.QtGui (QClipboard, QImage)
    PySide6.QtWidgets (QApplication)
    numpy
    engine.image_engine.ImageEngine (numpy ↔ QImage 변환)

사용 예시:
    mgr = ClipboardManager()
    image = mgr.get_image()           # 붙여넣기
    mgr.set_image(rendered_array)     # 복사
"""

import numpy as np
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication

from clipmark.engine.image_engine import ImageEngine


class ClipboardManager:

    def __init__(self) -> None:
        self._engine = ImageEngine()

    def get_image(self) -> QImage | None:
        """클립보드에서 이미지를 읽어 반환한다. 이미지가 없으면 None을 반환한다."""
        clipboard = QApplication.clipboard()
        qimage = clipboard.image()
        if qimage.isNull():
            return None
        return qimage

    def set_image(self, image: np.ndarray) -> None:
        """numpy BGR array를 QImage로 변환하여 클립보드에 저장한다."""
        qimage = self._engine.numpy_to_qimage(image)
        QApplication.clipboard().setImage(qimage)
