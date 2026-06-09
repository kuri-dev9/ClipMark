"""
models/annotation.py
--------------------
Annotation 데이터 클래스 정의.

역할:
    ClipMark의 모든 주석/마스킹 객체를 표현하는 단일 데이터 구조.
    type 필드로 도구 종류를 구분하며, 해당 type에 사용하지 않는 필드는 None이다.

주요 클래스/함수:
    Annotation(dataclass)
        type: str           — rect | arrow | highlight | blackbox | blur | mosaic | text
        x: int              — 좌측 상단 x 좌표 (px)
        y: int              — 좌측 상단 y 좌표 (px)
        w: int              — 너비 (px)
        h: int              — 높이 (px)
        color: str | None   — 선/채우기 색상 hex (예: "#FF0000")
        thickness: int | None — 선 두께 px
        text: str | None    — text type 전용: 표시할 문자열
        font_size: int | None — text type 전용: 글자 크기 px
        font_color: str | None — text type 전용: 글자 색상 hex
        opacity: float      — 불투명도 (0.0~1.0, highlighter 기본값 0.4)

의존성:
    dataclasses

사용 예시:
    from models.annotation import Annotation
    ann = Annotation(type="rect", x=10, y=20, w=100, h=50,
                     color="#FF0000", thickness=2)
"""

from dataclasses import dataclass, field

VALID_TYPES: frozenset[str] = frozenset(
    {"rect", "arrow", "highlight", "blackbox", "blur", "mosaic", "text"}
)


@dataclass
class Annotation:
    # 필수 필드
    type: str
    x: int
    y: int
    w: int
    h: int

    # 선택 필드 — 도구 종류에 따라 사용 여부가 다름
    color: str | None = None
    thickness: int | None = None
    text: str | None = None
    font_size: int | None = None
    font_color: str | None = None
    opacity: float = 1.0

    def __post_init__(self) -> None:
        if self.type not in VALID_TYPES:
            raise ValueError(
                f"Invalid annotation type: {self.type!r}. "
                f"Must be one of {sorted(VALID_TYPES)}"
            )
        if not (0.0 <= self.opacity <= 1.0):
            raise ValueError(
                f"opacity must be between 0.0 and 1.0, got {self.opacity}"
            )
