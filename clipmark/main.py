"""
main.py
-------
ClipMark 애플리케이션 진입점.

역할:
    QApplication을 초기화하고 MainWindow를 생성·표시한다.
    실행 시 클립보드에 이미지가 존재하면 자동으로 로드한다.

주요 클래스/함수:
    main() — QApplication 생성 및 이벤트 루프 시작

의존성:
    PySide6.QtWidgets.QApplication
    ui.main_window.MainWindow

사용 예시:
    python main.py
"""

import sys

from PySide6.QtWidgets import QApplication

from clipmark.ui.main_window import MainWindow


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("ClipMark")
    app.setApplicationVersion("0.1.0")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
