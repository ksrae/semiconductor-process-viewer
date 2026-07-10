"""ProcessController — 앱의 모든 상태를 소유하는 단일 소스(Single Source of Truth).

역할 분리 원칙 (planning.md 3.0):
- 이 클래스가 현재 스텝, 스텝 목록, 재질별 지오메트리를 전부 소유한다.
- QML은 프로퍼티에 바인딩하고 슬롯을 호출할 뿐, 어떤 데이터도 갖지 않는다.

데이터 흐름:
  QML 클릭 → selectStep(i) → _set_current() → 씬 재계산 → 지오메트리 갱신
          → Signal 통지 → QML 바인딩 자동 갱신
"""

from __future__ import annotations

from PySide6.QtCore import Property, QObject, Signal, Slot
from PySide6.QtGui import QVector3D
from PySide6.QtQml import QQmlEngine

from bridge.geometry import ProcessGeometry
from bridge.step_model import StepListModel
from core.mesh import build_mesh
from core.model import AABB
from core.scene_builder import build_scene, group_by_material
from core.yaml_loader import ProcessDefinition


class MaterialLayer(QObject):
    """재질 하나 = 지오메트리 하나. 렌더 속성(색/투명도)과 함께 QML에 노출."""

    def __init__(self, name: str, color: str, opacity: float, parent: QObject) -> None:
        super().__init__(parent)
        self._name = name
        self._color = color
        self._opacity = opacity
        # QQuick3DGeometry의 parent는 QQuick3DObject만 가능해 parent 없이 만든다.
        # 대신 이 레이어가 참조를 붙들고, QML의 JS GC가 지우지 못하게
        # C++(Python) 소유권을 명시한다.
        self._geometry = ProcessGeometry()
        QQmlEngine.setObjectOwnership(self._geometry, QQmlEngine.ObjectOwnership.CppOwnership)

    @Property(str, constant=True)
    def name(self) -> str:
        return self._name

    @Property(str, constant=True)
    def color(self) -> str:
        return self._color

    @Property(float, constant=True)
    def opacity(self) -> float:
        return self._opacity

    @Property(QObject, constant=True)
    def geometry(self) -> ProcessGeometry:
        return self._geometry


class ProcessController(QObject):
    """공정 재생 상태를 소유·제어한다."""

    currentStepChanged = Signal()

    def __init__(self, process: ProcessDefinition, parent=None) -> None:
        super().__init__(parent)
        self._process = process
        self._step_model = StepListModel(process.steps, self)
        self._layers = [
            MaterialLayer(name, spec.color, spec.opacity, self)
            for name, spec in process.materials.items()
        ]
        # 카메라 초기 구도를 위한 씬 전체(모든 스텝 적용 시) 경계
        center, self._scene_radius = self._full_scene_bounds()
        # 구조물이 원점 중앙에 오도록 모든 메시를 xz 방향으로 평행이동한다.
        # 이렇게 하면 원점의 축 헬퍼(녹색 수직선)가 구조물 중앙을 지난다.
        self._offset = (center.x(), 0.0, center.z())
        self._scene_center = QVector3D(0.0, center.y(), 0.0)
        self._current = -1  # _set_current가 항상 갱신하도록 무효값에서 시작
        self._set_current(len(process.steps))  # 시작은 전체 공정 완료 상태

    # --- 내부 로직 ---

    def _full_scene_bounds(self) -> tuple[QVector3D, float]:
        pieces = build_scene(self._process.steps)
        boxes = [p.box for p in pieces]
        if not boxes:
            return QVector3D(0, 0, 0), 100.0
        mins = [min(b.min[i] for b in boxes) for i in range(3)]
        maxs = [max(b.max[i] for b in boxes) for i in range(3)]
        center = QVector3D(*((mins[i] + maxs[i]) / 2 for i in range(3)))
        radius = max(maxs[i] - mins[i] for i in range(3)) / 2
        return center, radius

    def _set_current(self, value: int) -> None:
        value = max(0, min(len(self._process.steps), value))
        if value == self._current:
            return
        self._current = value
        self._rebuild_scene()
        self._step_model.set_current(value)
        self.currentStepChanged.emit()

    def _shift_to_center(self, box: AABB) -> AABB:
        """YAML 좌표의 박스를 원점 중심 표시 좌표로 평행이동."""
        ox, oy, oz = self._offset
        return AABB(
            (box.min[0] - ox, box.min[1] - oy, box.min[2] - oz),
            (box.max[0] - ox, box.max[1] - oy, box.max[2] - oz),
        )

    def _rebuild_scene(self) -> None:
        """현재 스텝까지의 씬을 재계산해 재질별 지오메트리에 주입."""
        pieces = build_scene(self._process.steps, self._current)
        groups = group_by_material(pieces)
        for layer in self._layers:
            boxes = [self._shift_to_center(b) for b in groups.get(layer.name, [])]
            layer.geometry.set_mesh(build_mesh(boxes))

    # --- QML에 노출되는 프로퍼티 ---

    @Property(str, constant=True)
    def processName(self) -> str:
        return self._process.name

    @Property(QObject, constant=True)
    def stepModel(self) -> StepListModel:
        return self._step_model

    @Property("QVariantList", constant=True)
    def layers(self) -> list[MaterialLayer]:
        return list(self._layers)

    @Property(int, notify=currentStepChanged)
    def currentStep(self) -> int:
        return self._current

    @Property(int, constant=True)
    def stepCount(self) -> int:
        return len(self._process.steps)

    @Property(bool, notify=currentStepChanged)
    def canGoPrev(self) -> bool:
        return self._current > 0

    @Property(bool, notify=currentStepChanged)
    def canGoNext(self) -> bool:
        return self._current < len(self._process.steps)

    @Property(QVector3D, constant=True)
    def sceneCenter(self) -> QVector3D:
        return self._scene_center

    @Property(float, constant=True)
    def sceneRadius(self) -> float:
        return self._scene_radius

    # --- QML이 호출하는 슬롯 (유저 의도 전달 통로) ---

    @Slot(int)
    def selectStep(self, index: int) -> None:
        """리스트에서 index번째 스텝 클릭 → 그 스텝까지 적용된 결과를 보여준다."""
        self._set_current(index + 1)

    @Slot()
    def goFirst(self) -> None:
        self._set_current(1)

    @Slot()
    def goPrev(self) -> None:
        self._set_current(self._current - 1)

    @Slot()
    def goNext(self) -> None:
        self._set_current(self._current + 1)

    @Slot()
    def goLast(self) -> None:
        self._set_current(len(self._process.steps))
