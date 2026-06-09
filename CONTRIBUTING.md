# Contributing to ClipMark

## 개발 환경 세팅

### 1. 저장소 클론

```bash
git clone <repo-url>
cd ClipMark
```

### 2. 가상 환경 생성 및 활성화

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux (CI 환경)
source .venv/bin/activate
```

### 3. 의존성 설치

```bash
pip install -r requirements.txt
```

### 4. 실행 확인

```bash
python main.py
```

---

## 코딩 컨벤션

### 기본 원칙

- **PEP 8** 준수
- **Type hint 필수**: 모든 함수 파라미터와 반환값에 타입을 명시한다
- 파일 상단에 모듈 docstring 작성 (기존 docstring 포맷 유지)
- 한 함수는 한 가지 책임만 가진다

### 타입 힌트 예시

```python
# 올바른 예
def add_annotation(self, annotation: Annotation) -> None: ...
def get_all(self) -> list[Annotation]: ...

# 잘못된 예 (타입 힌트 없음)
def add_annotation(self, annotation): ...
```

### 네이밍

| 대상 | 규칙 | 예시 |
|------|------|------|
| 클래스 | PascalCase | `AnnotationLayer` |
| 함수/메서드 | snake_case | `apply_blur` |
| 상수 | UPPER_SNAKE_CASE | `MAX_UNDO_STEPS = 50` |
| 프라이빗 | 언더스코어 prefix | `_undo_stack` |

### 포매터 / 린터

```bash
# 포맷 검사 (CI에서 실행됨)
pip install ruff
ruff check .
ruff format --check .
```

---

## 브랜치 전략

```
main
 └── develop
      ├── feature/rect-tool
      ├── feature/clipboard-export
      └── fix/blur-kernel-size
```

| 브랜치 | 용도 |
|--------|------|
| `main` | 릴리스 배포 전용. 직접 push 금지. |
| `develop` | 통합 브랜치. PR 대상 기본 브랜치. |
| `feature/*` | 기능 개발. develop에서 분기. |
| `fix/*` | 버그 수정. develop에서 분기. |
| `release/*` | 릴리스 준비. develop → main PR용. |

---

## PR 규칙

### 제목 형식

```
[type] 한 줄 요약

예시:
[feat] Rectangle 도구 구현
[fix] Blur 커널 크기 짝수 입력 시 크래시 수정
[refactor] AnnotationLayer Undo 스택 상한 50으로 제한
[docs] ARCHITECTURE.md 데이터 흐름 다이어그램 추가
[test] ImageEngine render() 원본 불변성 테스트 추가
```

| prefix | 용도 |
|--------|------|
| `feat` | 신규 기능 |
| `fix` | 버그 수정 |
| `refactor` | 기능 변경 없는 코드 개선 |
| `docs` | 문서 변경 |
| `test` | 테스트 추가/수정 |
| `chore` | 빌드, 설정, 의존성 변경 |

### PR 체크리스트

PR을 제출하기 전 아래를 확인한다.

- [ ] `ruff check .` 통과
- [ ] `pytest` 전체 통과
- [ ] 신규 기능은 테스트 포함
- [ ] 타입 힌트 누락 없음
- [ ] ARCHITECTURE.md 변경이 필요하면 함께 업데이트

---

## 테스트 실행 방법

### 전체 테스트

```bash
pytest
```

### 특정 모듈 테스트

```bash
pytest tests/test_annotation_layer.py
pytest tests/test_image_engine.py
pytest tests/test_clipboard_manager.py
```

### 커버리지 리포트

```bash
pip install pytest-cov
pytest --cov=clipmark --cov-report=term-missing
```

### pytest-qt 주의사항

ClipboardManager, AnnotationLayer 테스트는 QApplication이 필요하다.
`pytest-qt`가 설치되어 있으면 `qtbot` 픽스처를 통해 자동으로 처리된다.
headless 환경(CI)에서는 `QT_QPA_PLATFORM=offscreen` 환경변수를 설정한다.

```bash
# Windows CI
set QT_QPA_PLATFORM=offscreen && pytest

# Linux CI
QT_QPA_PLATFORM=offscreen pytest
```
