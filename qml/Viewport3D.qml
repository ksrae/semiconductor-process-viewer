import QtQuick
import QtQuick3D
import ProcessViewer  // Python에서 등록한 GridGeometry, AxisLineGeometry

// 3D 뷰포트 — 렌더링과 카메라 조작(뷰 전용)만 담당.
// 어떤 씬 데이터도 여기서 만들지 않는다. controller.layers의 지오메트리를 표시할 뿐.
View3D {
    id: view3d

    environment: SceneEnvironment {
        clearColor: "#0a0e1a"
        backgroundMode: SceneEnvironment.Color
        antialiasingMode: SceneEnvironment.MSAA
        antialiasingQuality: SceneEnvironment.High
    }

    camera: cameraRig.camera

    OrbitCameraRig {
        id: cameraRig
        position: controller.sceneCenter
        distance: controller.sceneRadius * 4.2
    }

    DirectionalLight {
        eulerRotation: Qt.vector3d(-42, -55, 0)
        brightness: 1.3
        ambientColor: "#333844"
    }
    DirectionalLight {
        eulerRotation: Qt.vector3d(-15, 125, 0)
        brightness: 0.45
    }

    // ---- 공정 결과 (재질별 메시, Python이 소유한 지오메트리) ----
    Repeater3D {
        model: controller.layers
        Model {
            required property var modelData
            geometry: modelData.geometry
            materials: PrincipledMaterial {
                baseColor: modelData.color
                opacity: modelData.opacity
                alphaMode: modelData.opacity < 1.0
                           ? PrincipledMaterial.Blend : PrincipledMaterial.Opaque
                roughness: 0.55
                cullMode: Material.BackFaceCulling
            }
        }
    }

    // ---- 바닥 그리드 + 원점 축 (장식, 지오메트리는 Python 생성) ----
    Model {
        geometry: GridGeometry { size: controller.sceneRadius * 8; spacing: controller.sceneRadius / 2.5 }
        materials: DefaultMaterial { lighting: DefaultMaterial.NoLighting; diffuseColor: "#1c2437" }
        castsShadows: false
        receivesShadows: false
    }
    Repeater3D {
        model: 3
        Model {
            required property int index
            geometry: AxisLineGeometry { axis: index; length: controller.sceneRadius * 2.5 }
            materials: DefaultMaterial {
                lighting: DefaultMaterial.NoLighting
                diffuseColor: ["#e5484d", "#46a758", "#3e63dd"][index]  // x=빨강, y=초록, z=파랑
            }
        }
    }

    // ---- 카메라 조작 (뷰 전용 상태 — QML 소유 허용 예외) ----
    MouseArea {
        anchors.fill: parent
        acceptedButtons: Qt.LeftButton | Qt.RightButton

        property real lastX: 0
        property real lastY: 0

        onPressed: (mouse) => { lastX = mouse.x; lastY = mouse.y }
        onPositionChanged: (mouse) => {
            const dx = mouse.x - lastX
            const dy = mouse.y - lastY
            lastX = mouse.x
            lastY = mouse.y
            if (mouse.buttons & Qt.LeftButton)
                cameraRig.orbit(dx, dy)
            else if (mouse.buttons & Qt.RightButton)
                cameraRig.pan(dx, dy)
        }
        onWheel: (wheel) => cameraRig.zoom(wheel.angleDelta.y)
        onDoubleClicked: cameraRig.reset()
    }

    // 조작 안내 (참고 이미지 하단 우측 스타일)
    Text {
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.margins: 12
        text: "Left: Rotate  ·  Scroll: Zoom  ·  Right: Pan  ·  Double-click: Reset"
        color: "#4b5674"
        font.pixelSize: 11
    }
}
