# build.spec
# ----------
# PyInstaller 빌드 스펙 — ClipMark Windows 단일 exe
#
# 빌드 방법:
#   pip install pyinstaller
#   pyinstaller build.spec
#
# 출력: dist/ClipMark.exe

# ---------------------------------------------------------------------------
# 공통 유틸리티
# ---------------------------------------------------------------------------
import sys
from pathlib import Path

ROOT = Path(SPECPATH)  # build.spec 위치 = 프로젝트 루트

# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------
a = Analysis(
    # 진입점
    scripts=[str(ROOT / "clipmark" / "main.py")],

    # 모듈 탐색 경로 — clipmark 패키지를 찾을 수 있도록 루트 포함
    pathex=[str(ROOT)],

    # 바이너리 의존성 (자동 탐지이지만 OpenCV DLL 누락 방지용으로 명시)
    binaries=[],

    # 데이터 파일: 아이콘 등 리소스를 exe와 함께 번들
    datas=[
        (str(ROOT / "clipmark" / "resources"), "resources"),
    ],

    # Hidden import — PyInstaller가 자동 탐지하지 못하는 모듈
    hiddenimports=[
        # OpenCV: C 확장 모듈은 자동 감지되지 않을 수 있음
        "cv2",
        "cv2.gapi",
        "cv2.gapi.wip",
        # numpy 내부 모듈
        "numpy",
        "numpy.core._dtype_ctypes",
        # PySide6 플러그인 — 이미지 포맷 (PNG, JPEG) 디코더
        "PySide6.QtCore",
        "PySide6.QtGui",
        "PySide6.QtWidgets",
        # TODO: 확인 필요 — 실제 빌드 후 missing import 가 있으면 여기에 추가
    ],

    # hook 디렉토리 — 커스텀 PyInstaller hook 필요 시 추가
    hookspath=[],

    # 런타임 hook — 앱 시작 직전에 실행할 코드 (환경변수 설정 등)
    runtime_hooks=[],

    # 제외할 모듈 (번들 크기 축소)
    excludes=[
        "tkinter",
        "matplotlib",
        "scipy",
        "pandas",
        "IPython",
    ],

    # zip 압축 여부 (True 시 번들 크기 감소, 로드 속도 소폭 증가)
    noarchive=False,

    # Python 최적화 레벨 (0: 없음, 1: assert 제거, 2: docstring도 제거)
    optimize=1,
)

# ---------------------------------------------------------------------------
# PYZ — 순수 Python 모듈 압축 아카이브
# ---------------------------------------------------------------------------
pyz = PYZ(a.pure)

# ---------------------------------------------------------------------------
# EXE — 단일 실행 파일
# ---------------------------------------------------------------------------
exe = EXE(
    pyz,
    a.scripts,

    # onefile 모드: 아래 세 줄을 함께 포함해야 단일 exe 생성
    a.binaries,
    a.datas,
    [],

    name="ClipMark",

    # 디버그 빌드 여부 (배포 시 False)
    debug=False,

    # 부트로더 stdout 리디렉션 비활성화
    bootloader_ignore_signals=False,

    # .pyd / .dll 파일 strip (Windows에서는 효과 없음)
    strip=False,

    # UPX 압축 — 설치된 경우 사용 (번들 크기 30~50% 감소)
    # UPX가 없으면 False로 자동 처리됨
    upx=True,
    upx_exclude=[
        # PySide6 DLL은 UPX 압축 시 오작동할 수 있으므로 제외
        "Qt6Core.dll",
        "Qt6Gui.dll",
        "Qt6Widgets.dll",
    ],

    # 런타임 임시 디렉토리 (None = 시스템 temp 사용)
    runtime_tmpdir=None,

    # 콘솔 창 표시 여부 (GUI 앱이므로 False)
    console=False,

    # Windows 앱 매니페스트 — DPI 인식 설정
    # 고DPI 모니터에서 흐릿하게 표시되는 문제 방지
    uac_admin=False,

    # 앱 아이콘
    # TODO: 확인 필요 — resources/icons/app.ico 파일 생성 후 주석 해제
    # icon=str(ROOT / "clipmark" / "resources" / "icons" / "app.ico"),

    # 버전 정보 파일 (Windows 속성 탭에 표시)
    # TODO: 확인 필요 — version_info.txt 생성 후 주석 해제
    # version=str(ROOT / "version_info.txt"),
)
