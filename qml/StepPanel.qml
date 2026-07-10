import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

// 좌측 공정 스텝 패널 — 표시와 슬롯 호출만 한다.
// 데이터(스텝 목록, 현재 스텝, 버튼 활성화)는 전부 controller 소유.
Rectangle {
    id: panel
    color: "#10162a"

    readonly property color accentColor: "#3e63dd"
    readonly property color depositColor: "#46a758"
    readonly property color etchColor: "#e5484d"

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 14
        spacing: 10

        // ---- 헤더 ----
        RowLayout {
            Layout.fillWidth: true
            Text {
                text: "⚙ Process Steps"
                color: "#e8ecf8"
                font.pixelSize: 16
                font.bold: true
            }
            Item { Layout.fillWidth: true }
        }
        Text {
            text: "Step " + controller.currentStep + " / " + controller.stepCount
            color: "#7b87a8"
            font.pixelSize: 12
        }

        Rectangle { Layout.fillWidth: true; height: 1; color: "#1e2740" }

        // ---- 스텝 리스트 ----
        ListView {
            id: stepList
            Layout.fillWidth: true
            Layout.fillHeight: true
            model: controller.stepModel
            spacing: 6
            clip: true

            delegate: Rectangle {
                id: row
                required property int index
                required property string name
                required property string action
                required property string material
                required property bool done
                required property bool isCurrent

                width: stepList.width
                height: 52
                radius: 8
                color: isCurrent ? "#1c2745" : (rowMouse.containsMouse ? "#161f38" : "#131a30")
                border.width: isCurrent ? 1 : 0
                border.color: panel.accentColor

                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 10
                    anchors.rightMargin: 12
                    spacing: 10

                    // 액션 뱃지: Deposit=초록, Etch=빨강
                    Rectangle {
                        width: 26; height: 26; radius: 13
                        color: row.action === "deposit" ? panel.depositColor : panel.etchColor
                        opacity: row.done ? 1.0 : 0.35
                        Text {
                            anchors.centerIn: parent
                            text: row.action === "deposit" ? "+" : "−"
                            color: "white"
                            font.pixelSize: 15
                            font.bold: true
                        }
                    }

                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 1
                        Text {
                            Layout.fillWidth: true
                            text: row.name
                            color: row.done ? "#e8ecf8" : "#5b6584"
                            font.pixelSize: 13
                            font.bold: row.isCurrent
                            elide: Text.ElideRight
                        }
                        Text {
                            Layout.fillWidth: true
                            text: row.action === "deposit" ? row.material : "etch"
                            color: "#5b6584"
                            font.pixelSize: 10
                            elide: Text.ElideRight
                        }
                    }

                    Text {
                        text: "✓"
                        visible: row.done
                        color: panel.depositColor
                        font.pixelSize: 13
                        font.bold: true
                    }
                }

                MouseArea {
                    id: rowMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    onClicked: controller.selectStep(row.index)
                }
            }
        }

        Rectangle { Layout.fillWidth: true; height: 1; color: "#1e2740" }

        // ---- 네비게이션: 처음 / 이전 / 다음 / 마지막 ----
        RowLayout {
            Layout.fillWidth: true
            spacing: 6

            component NavButton: Button {
                property string glyph
                Layout.fillWidth: true
                implicitHeight: 34
                contentItem: Text {
                    text: parent.glyph
                    color: parent.enabled ? "#e8ecf8" : "#3a445f"
                    font.pixelSize: 14
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }
                background: Rectangle {
                    radius: 6
                    color: parent.down ? "#26335c" : (parent.hovered && parent.enabled ? "#1c2745" : "#161f38")
                }
            }

            NavButton { glyph: "⏮"; enabled: controller.canGoPrev; onClicked: controller.goFirst() }
            NavButton { glyph: "◀";  enabled: controller.canGoPrev; onClicked: controller.goPrev() }
            NavButton { glyph: "▶";  enabled: controller.canGoNext; onClicked: controller.goNext() }
            NavButton { glyph: "⏭"; enabled: controller.canGoNext; onClicked: controller.goLast() }
        }
    }
}
