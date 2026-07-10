import QtQuick
import QtQuick3D

// 오르빗 카메라 — 타깃(이 Node의 위치)을 중심으로 도는 카메라.
//
// [교육 노트] Node 계층으로 구현하는 오르빗 카메라
//   rig(타깃 위치, yaw 회전) > pitchNode(pitch 회전) > camera(z축으로 distance만큼 후퇴)
// 회전값만 바꾸면 카메라의 위치·방향이 자동으로 따라온다.
//
// 카메라 상태(yaw/pitch/distance)는 "어떻게 볼까"에 해당하는 뷰 전용 상태이므로
// 예외적으로 QML이 소유한다 (planning.md 3.0).
Node {
    id: rig

    property real yaw: -35
    property real pitch: -28
    property real distance: 280

    readonly property real minPitch: -85
    readonly property real maxPitch: 85
    readonly property real minDistance: 30
    readonly property real maxDistance: 1500

    // 초기값 저장 → reset()에서 복원.
    // readonly property 바인딩으로 쓰면 pan/orbit 후 값이 따라 움직이므로
    // 생성 완료 시점에 한 번만 복사해 둔다.
    property vector3d _homePosition
    property real _homeYaw
    property real _homePitch
    property real _homeDistance
    Component.onCompleted: {
        _homePosition = position
        _homeYaw = yaw
        _homePitch = pitch
        _homeDistance = distance
    }

    readonly property alias camera: cameraNode

    eulerRotation.y: yaw

    Node {
        eulerRotation.x: rig.pitch
        PerspectiveCamera {
            id: cameraNode
            position: Qt.vector3d(0, 0, rig.distance)
            clipNear: 1
            clipFar: 8000
        }
    }

    function orbit(dx, dy) {
        yaw -= dx * 0.4
        pitch = Math.max(minPitch, Math.min(maxPitch, pitch - dy * 0.4))
    }

    function zoom(wheelDelta) {
        // 지수 감쇠: 가까울수록 조금씩, 멀수록 크게 움직여 조작감이 일정하다
        const factor = Math.pow(0.9985, wheelDelta)
        distance = Math.max(minDistance, Math.min(maxDistance, distance * factor))
    }

    function pan(dx, dy) {
        // 카메라 기준 오른쪽/위쪽 방향으로 타깃을 이동
        const speed = distance * 0.0015
        const yawRad = yaw * Math.PI / 180
        const pitchRad = pitch * Math.PI / 180
        // 카메라의 월드 right 벡터 (yaw 회전만 영향)
        const rx = Math.cos(yawRad), rz = -Math.sin(yawRad)
        // 카메라의 월드 up 벡터 (yaw·pitch 회전 적용)
        const ux = Math.sin(yawRad) * Math.sin(pitchRad)
        const uy = Math.cos(pitchRad)
        const uz = Math.cos(yawRad) * Math.sin(pitchRad)
        position = Qt.vector3d(
            position.x + (-dx * rx + dy * ux) * speed,
            position.y + (dy * uy) * speed,
            position.z + (-dx * rz + dy * uz) * speed)
    }

    function reset() {
        position = _homePosition
        yaw = _homeYaw
        pitch = _homePitch
        distance = _homeDistance
    }
}
