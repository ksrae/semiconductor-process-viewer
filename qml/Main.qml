import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

// 메인 창 — 레이아웃과 키보드 → 슬롯 연결만 담당한다.
// 데이터/상태는 전부 Python(controller) 소유 (planning.md 3.0).
ApplicationWindow {
    id: window
    width: 1280
    height: 800
    visible: true
    title: (typeof controller !== "undefined" ? controller.processName + " — " : "")
           + "Semiconductor Process Viewer by sungrae"
    color: "#0a0e1a"

    // YAML 로드 실패 시 에러 화면, 정상이면 앱 화면
    Loader {
        anchors.fill: parent
        sourceComponent: loadError.length > 0 ? errorView : appView
    }

    Component {
        id: appView
        RowLayout {
            spacing: 0
            StepPanel {
                Layout.preferredWidth: 280
                Layout.fillHeight: true
            }
            Viewport3D {
                Layout.fillWidth: true
                Layout.fillHeight: true
            }
        }
    }

    Component {
        id: errorView
        Item {
            ColumnLayout {
                anchors.centerIn: parent
                spacing: 12
                Text {
                    text: "⚠ 공정 파일을 열 수 없습니다"
                    color: "#e5484d"
                    font.pixelSize: 20
                    font.bold: true
                    Layout.alignment: Qt.AlignHCenter
                }
                Text {
                    text: loadError
                    color: "#aab3cc"
                    font.pixelSize: 13
                    wrapMode: Text.Wrap
                    Layout.maximumWidth: 600
                    Layout.alignment: Qt.AlignHCenter
                    horizontalAlignment: Text.AlignHCenter
                }
            }
        }
    }

    // 키보드 내비게이션 — 계산 없이 슬롯 호출만
    Shortcut { sequence: "Left";  onActivated: controller.goPrev() }
    Shortcut { sequence: "Right"; onActivated: controller.goNext() }
    Shortcut { sequence: "Home";  onActivated: controller.goFirst() }
    Shortcut { sequence: "End";   onActivated: controller.goLast() }
}
