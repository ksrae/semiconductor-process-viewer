# -*- mode: python ; coding: utf-8 -*-

# 이 앱이 쓰지 않는 대형 Qt 모듈들.
# PyInstaller는 QML 앱이 어떤 QML 모듈을 쓸지 알 수 없어 전부 담기 때문에
# (QtWebEngine 하나가 200MB+) 여기서 명시적으로 걸러낸다.
UNUSED_QT = (
    "QtWebEngine", "QtPdf", "QtGraphs", "QtCharts", "QtDataVisualization",
    "QtVirtualKeyboard", "QtMultimedia", "QtQuick3DPhysics", "QtQuick3DXr",
    "QtLocation", "QtPositioning", "QtWebView", "QtWebSockets", "QtWebChannel",
    "QtSensors", "QtSerialPort", "QtNfc", "QtBluetooth", "QtRemoteObjects",
    "QtScxml", "QtStateMachine", "QtTextToSpeech", "QtDesigner", "QtTest",
    "QtLanguageServer", "QtHttpServer", "QtQuickEffectMaker", "QtGrpc",
    "QtProtobuf", "Qt3D", "QtQuickTimeline", "QtSpatialAudio", "QtSql",
)


def keep(entry):
    dest = entry[0]
    return not any(name in dest for name in UNUSED_QT)


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('qml', 'qml'), ('process.yaml', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["PySide6.QtWebEngineCore", "PySide6.QtWebEngineQuick",
              "PySide6.QtPdf", "PySide6.QtSql", "PySide6.QtTest"],
    noarchive=False,
    optimize=0,
)
a.binaries = [e for e in a.binaries if keep(e)]
a.datas = [e for e in a.datas if keep(e)]
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='SemiconductorProcessViewer',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='SemiconductorProcessViewer',
)
app = BUNDLE(
    coll,
    name='SemiconductorProcessViewer.app',
    icon=None,
    bundle_identifier=None,
)
