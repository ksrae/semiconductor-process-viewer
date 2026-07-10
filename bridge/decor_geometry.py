"""뷰 장식용 라인 지오메트리 (바닥 그리드, 원점 축).

내장 프리미티브 금지 규칙에 따라 그리드·축도 Python에서 정점을 만든다.

[교육 노트] 라인 프리미티브
삼각형 대신 PrimitiveType.Lines를 쓰면 정점 2개당 선분 하나가 그려진다.
선은 조명이 필요 없으므로 법선 없이 위치만 넣는다 (stride 12바이트).
"""

from __future__ import annotations

import struct

from PySide6.QtCore import Property, QByteArray, Signal
from PySide6.QtGui import QVector3D
from PySide6.QtQml import QmlElement
from PySide6.QtQuick3D import QQuick3DGeometry

QML_IMPORT_NAME = "ProcessViewer"
QML_IMPORT_MAJOR_VERSION = 1


class _LineGeometryBase(QQuick3DGeometry):
    """위치 전용(stride 12) 라인 지오메트리 공통 부분."""

    def _set_lines(self, points: list[tuple[float, float, float]]) -> None:
        """(시작, 끝) 쌍이 이어진 점 목록을 라인 버퍼로 주입."""
        self.clear()
        self.setStride(12)
        self.setPrimitiveType(QQuick3DGeometry.PrimitiveType.Lines)
        self.addAttribute(
            QQuick3DGeometry.Attribute.PositionSemantic, 0,
            QQuick3DGeometry.Attribute.ComponentType.F32Type,
        )
        data = bytearray()
        for p in points:
            data += struct.pack("<3f", *p)
        self.setVertexData(QByteArray(bytes(data)))
        if points:
            xs, ys, zs = zip(*points)
            self.setBounds(
                QVector3D(min(xs), min(ys), min(zs)),
                QVector3D(max(xs), max(ys), max(zs)),
            )
        self.update()


@QmlElement
class GridGeometry(_LineGeometryBase):
    """y=0 평면의 정사각 그리드. QML에서 size/spacing만 지정한다."""

    changed = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._size = 400.0
        self._spacing = 20.0
        self._rebuild()

    def _rebuild(self) -> None:
        half = self._size / 2
        points = []
        n = int(self._size / self._spacing)
        for i in range(n + 1):
            t = -half + i * self._spacing
            points += [(t, 0.0, -half), (t, 0.0, half)]   # z 방향 선
            points += [(-half, 0.0, t), (half, 0.0, t)]   # x 방향 선
        self._set_lines(points)

    @Property(float, notify=changed)
    def size(self) -> float:
        return self._size

    @size.setter
    def size(self, value: float) -> None:
        if value != self._size:
            self._size = value
            self._rebuild()
            self.changed.emit()

    @Property(float, notify=changed)
    def spacing(self) -> float:
        return self._spacing

    @spacing.setter
    def spacing(self, value: float) -> None:
        if value > 0 and value != self._spacing:
            self._spacing = value
            self._rebuild()
            self.changed.emit()


@QmlElement
class AxisLineGeometry(_LineGeometryBase):
    """원점에서 한 축 방향으로 뻗는 선. axis: 0=x, 1=y, 2=z."""

    changed = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._axis = 0
        self._length = 100.0
        self._rebuild()

    def _rebuild(self) -> None:
        end = [0.0, 0.0, 0.0]
        end[self._axis] = self._length
        self._set_lines([(0.0, 0.0, 0.0), tuple(end)])

    @Property(int, notify=changed)
    def axis(self) -> int:
        return self._axis

    @axis.setter
    def axis(self, value: int) -> None:
        if value in (0, 1, 2) and value != self._axis:
            self._axis = value
            self._rebuild()
            self.changed.emit()

    @Property(float, notify=changed)
    def length(self) -> float:
        return self._length

    @length.setter
    def length(self, value: float) -> None:
        if value != self._length:
            self._length = value
            self._rebuild()
            self.changed.emit()
