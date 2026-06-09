# ClipMark — Architecture

## 전체 레이어 구조

```
┌─────────────────────────────────────────────┐
│                    UI Layer                  │
│   main_window.py  toolbar.py  canvas.py     │
└────────────────────┬────────────────────────┘
                     │ 이벤트 / 명령
┌────────────────────▼────────────────────────┐
│                  Tools Layer                 │
│  rect  arrow  highlighter  blackbox          │
│  blur  mosaic  text   (base_tool)            │
└────────────────────┬────────────────────────┘
                     │ Annotation 객체 생성
┌────────────────────▼────────────────────────┐
│                 Engine Layer                 │
│   annotation_layer.py   image_engine.py     │
│   clipboard_manager.py                      │
└────────────────────┬────────────────────────┘
                     │ 데이터 구조
┌────────────────────▼────────────────────────┐
│                 Models Layer                 │
│              annotation.py                  │
└─────────────────────────────────────────────┘
```

---

## 각 모듈의 역할과 책임

### UI Layer

| 모듈 | 책임 |
|------|------|
| `main_window.py` | QMainWindow 구성, 레이아웃 조립, 단축키 등록, Toolbar·Canvas 연결 |
| `toolbar.py` | 도구 선택 버튼, 색상 선택기, 두께 슬라이더 |
| `canvas.py` | QGraphicsScene 기반 캔버스, 마우스 이벤트 수신 및 Tool에 위임, Annotation 렌더링 |

### Tools Layer

| 모듈 | 책임 |
|------|------|
| `base_tool.py` | 추상 베이스 클래스. `on_press`, `on_move`, `on_release` 인터페이스 정의 |
| `rect_tool.py` | 드래그로 Rectangle Annotation 생성 |
| `arrow_tool.py` | 드래그로 Arrow Annotation 생성 |
| `highlighter_tool.py` | 드래그로 Highlighter Annotation 생성 (opacity 0.4) |
| `blackbox_tool.py` | 드래그로 BlackBox Annotation 생성 |
| `blur_tool.py` | 드래그로 Blur Annotation 생성 (GaussianBlur kernel 15×15) |
| `mosaic_tool.py` | 드래그로 Mosaic Annotation 생성 (셀 크기 10px) |
| `text_tool.py` | 클릭 위치에 텍스트 입력 다이얼로그 표시 후 Text Annotation 생성 |

### Engine Layer

| 모듈 | 책임 |
|------|------|
| `annotation_layer.py` | Annotation 객체 리스트 CRUD, Undo/Redo 스택 관리 |
| `image_engine.py` | OpenCV 기반 블러·모자이크 처리, 원본+Annotation 병합 렌더링 |
| `clipboard_manager.py` | Qt Clipboard API로 이미지 읽기/쓰기 |

### Models Layer

| 모듈 | 책임 |
|------|------|
| `annotation.py` | `Annotation` 데이터클래스 정의. 모든 도구 타입의 공통 속성 포함 |

---

## Annotation Layer 동작 방식

### 핵심 원칙

> **원본 이미지는 절대 변경하지 않는다.**

1. **원본 보존**: 로드된 이미지는 `_original_image` 에 고정. 편집 중 절대 수정하지 않는다.
2. **Overlay**: 사용자 편집 작업은 `List[Annotation]` 에 누적된다.
3. **Export 시 병합(Render)**: `image_engine.render()` 가 원본 위에 Annotation 리스트를 순서대로 그려 최종 이미지를 생성한다.

```
원본 이미지 (불변)
        │
        │  render() 호출
        ▼
  [원본 numpy array 복사]
        │
        ├─ Annotation[0] 적용 (rect)
        ├─ Annotation[1] 적용 (blur)
        ├─ Annotation[2] 적용 (text)
        └─ ...
        │
        ▼
  최종 출력 이미지 (numpy array)
        │
        ├─ 캔버스 미리보기 (QPixmap 변환)
        └─ 클립보드 / PNG 저장
```

---

## Undo / Redo 구현 방식 (스냅샷 방식)

`annotation_layer.py` 내부에 두 개의 스택을 유지한다.

```python
_undo_stack: List[List[Annotation]]  # 이전 상태 스냅샷
_redo_stack: List[List[Annotation]]  # 취소된 상태 스냅샷
_annotations: List[Annotation]       # 현재 상태
```

### 동작 흐름

```
Annotation 추가 시:
  1. deepcopy(_annotations) → _undo_stack에 push
  2. _redo_stack 초기화
  3. _annotations에 새 항목 append

Undo (Ctrl+Z):
  1. deepcopy(_annotations) → _redo_stack에 push
  2. _undo_stack에서 pop → _annotations 교체

Redo (Ctrl+Y):
  1. deepcopy(_annotations) → _undo_stack에 push
  2. _redo_stack에서 pop → _annotations 교체
```

스냅샷 방식은 구현이 단순하고 각 Annotation 객체가 경량이므로
MVP 규모에서 성능 문제가 발생하지 않는다.

---

## 데이터 흐름 다이어그램

### 이미지 로드 (클립보드)

```mermaid
sequenceDiagram
    actor User
    participant MainWindow
    participant ClipboardManager
    participant AnnotationLayer
    participant Canvas

    User->>MainWindow: Ctrl+V (또는 앱 실행)
    MainWindow->>ClipboardManager: get_image()
    ClipboardManager-->>MainWindow: QImage
    MainWindow->>AnnotationLayer: set_original_image(image)
    AnnotationLayer-->>MainWindow: OK
    MainWindow->>Canvas: refresh()
    Canvas-->>User: 이미지 표시
```

### 편집 → 클립보드 복사

```mermaid
sequenceDiagram
    actor User
    participant Canvas
    participant Tool
    participant AnnotationLayer
    participant ImageEngine
    participant ClipboardManager

    User->>Canvas: 마우스 드래그
    Canvas->>Tool: on_press / on_move / on_release
    Tool->>AnnotationLayer: add_annotation(annotation)
    AnnotationLayer->>Canvas: annotations_changed (signal)
    Canvas->>ImageEngine: render(original, annotations)
    ImageEngine-->>Canvas: QPixmap (미리보기 갱신)

    User->>Canvas: Ctrl+C
    Canvas->>ImageEngine: render(original, annotations)
    ImageEngine-->>Canvas: numpy array
    Canvas->>ClipboardManager: set_image(image)
    ClipboardManager-->>User: 클립보드에 복사 완료
```

---

## Annotation 객체 스키마

```python
@dataclass
class Annotation:
    type: str           # rect | arrow | highlight | blackbox | blur | mosaic | text
    x: int
    y: int
    w: int
    h: int
    color: str | None       = None   # hex 색상 (#FF0000)
    thickness: int | None   = None   # px 단위
    text: str | None        = None   # text type 전용
    font_size: int | None   = None   # text type 전용
    font_color: str | None  = None   # text type 전용
    opacity: float          = 1.0    # highlighter: 0.4
```

---

## 성능 고려사항

| 항목 | 전략 |
|------|------|
| 캔버스 미리보기 | Annotation 추가/변경 시에만 render() 재호출 |
| Blur / Mosaic | 드래그 중(on_move)은 QGraphicsRect 프리뷰만 표시, on_release 시 OpenCV 처리 |
| 대용량 이미지 | 렌더링은 원본 해상도 유지, 캔버스 표시는 뷰포트에 맞게 Qt 스케일링 |
| Undo 스택 한도 | 최대 50단계로 제한 (메모리 200MB 기준 준수) |
