# ClipMark

캡처한 이미지를 10초 안에 주석 처리하고 클립보드로 복사하는 Windows 경량 스크린샷 편집 유틸리티.

---

## 주요 기능

| 도구 | 설명 |
|------|------|
| Rectangle | 사각형 그리기 (빨강/파랑/노랑/검정, 두께 조절) |
| Arrow | 화살표 그리기 (빨강/파랑/노랑/검정, 두께 조절) |
| Highlighter | 반투명 형광펜 강조 (노랑/초록/분홍) |
| Black Box | 민감정보 완전 차단 (검정 박스) |
| Blur | GaussianBlur 블러 처리 |
| Mosaic | 픽셀화 모자이크 처리 |
| Text | 폰트·크기·색상 지정 텍스트 추가 |
| Clipboard Export | 편집 완료 이미지를 클립보드로 즉시 복사 |

- 원본 이미지 보존 (Annotation Layer 분리 구조)
- Undo / Redo 지원
- 클립보드 이미지 자동 로드 (PrintScreen 캡처 후 바로 사용)
- PNG 파일 열기 / 저장
- 100% 오프라인 동작, 외부 전송 없음

---

## 설치 방법

Python 3.10 이상 필요.

```bash
pip install -r requirements.txt
```

---

## 실행 방법

```bash
python main.py
```

실행 시 클립보드에 이미지가 있으면 자동으로 로드된다.

---

## 빌드 방법 (단일 exe)

```bash
pip install pyinstaller
pyinstaller build.spec
```

빌드 결과물은 `dist/ClipMark.exe`에 생성된다.

---

## 단축키

| 단축키 | 기능 |
|--------|------|
| `Ctrl+V` | 클립보드 이미지 붙여넣기 |
| `Ctrl+C` | 편집 이미지 클립보드 복사 |
| `Ctrl+S` | PNG로 저장 |
| `Ctrl+Z` | Undo |
| `Ctrl+Y` | Redo |
| `ESC` | 현재 도구 선택 해제 |
| `R` | Rectangle 도구 |
| `A` | Arrow 도구 |
| `H` | Highlighter 도구 |
| `B` | Black Box 도구 |
| `U` | Blur 도구 |
| `M` | Mosaic 도구 |
| `T` | Text 도구 |

---

## 비기능 요구사항

| 항목 | 기준 |
|------|------|
| 실행 속도 | 1초 이내 |
| 이미지 로드 | 1920×1080 기준 1초 이내 |
| 메모리 | 200MB 이하 |
| 최소 OS | Windows 10 이상 |

---

## 로드맵

### V0.1 — MVP (현재)
- 클립보드 / 파일 이미지 로드
- Rectangle, Arrow, Highlighter, Black Box, Blur, Mosaic, Text 도구
- Undo / Redo
- 클립보드 Export
- PNG 저장

### V0.2
- OCR 지원 (PaddleOCR 또는 EasyOCR)
- 텍스트 영역 선택 시 색상·크기 자동 매칭
- 마지막 사용 폰트 기억
- OCR 인식 텍스트 사용자 수정 기능

### V0.3
- Smart Masking: IP 주소, 이메일, 전화번호, 주민번호 패턴 자동 감지 및 마스킹 제안

---

## 라이선스

<!-- TODO: 확인 필요 — 라이선스 정책 결정 후 명시 -->
MIT License
