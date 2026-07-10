"""반도체 공정 시뮬레이터 엔트리포인트.

역할 분리 원칙 (planning.md 3.0):
- Python: 데이터·상태·로직 전담 (YAML 파싱, 불리언 연산, 메시 생성)
- QML: 뷰 전용 (바인딩과 슬롯 호출만)

실행: python main.py [공정파일.yaml]   (생략 시 process.yaml)
"""

import signal
import sys
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

# QML_ELEMENT 등록은 모듈 import 시점에 일어난다
from bridge.controller import ProcessController
from bridge import decor_geometry  # noqa: F401  (GridGeometry, AxisLineGeometry 등록)
from core.yaml_loader import ProcessFileError, load_process

def _resource_dir() -> Path:
    """qml/·process.yaml이 들어 있는 폴더.

    PyInstaller로 묶인 실행 파일에서는 소스 트리가 없고, 번들 내부의
    임시 추출 폴더(sys._MEIPASS)에 리소스가 들어 있다.
    """
    if getattr(sys, "frozen", False):  # PyInstaller 실행 파일인가?
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


PROJECT_DIR = _resource_dir()


def main() -> int:
    app = QGuiApplication(sys.argv)
    app.setApplicationName("Semiconductor Process Viewer by sungrae")
    # macOS 네이티브 스타일은 버튼 커스터마이징을 지원하지 않아 Basic으로 고정
    QQuickStyle.setStyle("Basic")

    yaml_path = Path(sys.argv[1]) if len(sys.argv) > 1 else PROJECT_DIR / "process.yaml"

    controller = None
    load_error = ""
    try:
        process = load_process(yaml_path)
        controller = ProcessController(process)
    except ProcessFileError as e:
        load_error = str(e)

    # 터미널에서 Ctrl+C(SIGINT)로 꺼도 traceback 없이 정상 종료되도록.
    # Qt 이벤트 루프는 Python 코드가 돌 때만 시그널을 처리하므로,
    # 주기적으로 인터프리터를 깨우는 빈 타이머가 필요하다.
    signal.signal(signal.SIGINT, lambda *_: app.quit())
    sigint_waker = QTimer()
    sigint_waker.timeout.connect(lambda: None)
    sigint_waker.start(200)

    engine = QQmlApplicationEngine()
    try:
        context = engine.rootContext()
        context.setContextProperty("controller", controller)
        context.setContextProperty("loadError", load_error)
        engine.load(str(PROJECT_DIR / "qml" / "Main.qml"))

        if not engine.rootObjects():
            return 1
        return app.exec()
    finally:
        # 어떤 경로로 끝나든 QML(engine)이 controller보다 먼저 파괴되어야
        # "Cannot read property of null" 바인딩 오류가 나지 않는다
        del engine


if __name__ == "__main__":
    sys.exit(main())
