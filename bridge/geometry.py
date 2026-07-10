"""Python에서 만든 메시를 QtQuick3D에 넘기는 다리(QQuick3DGeometry).

[교육 노트] QQuick3DGeometry가 하는 일
QML의 Model은 보통 내장 프리미티브(#Cube 등)를 쓰지만, 이 프로젝트는
정점 데이터를 Python에서 직접 만들어 GPU에 올린다. QQuick3DGeometry는
"바이너리 정점/인덱스 버퍼 + 데이터 배치 설명(어트리뷰트)"을 담는 그릇이다.

정점 버퍼 배치 (stride = 24바이트):
  ┌─────────────┬─────────────┐
  │ x  y  z     │ nx ny nz    │  float32 × 6
  │ offset 0    │ offset 12   │
  └─────────────┴─────────────┘
"""

from __future__ import annotations

from PySide6.QtCore import QByteArray
from PySide6.QtGui import QVector3D
from PySide6.QtQml import QmlElement
from PySide6.QtQuick3D import QQuick3DGeometry

from core.mesh import MeshData

QML_IMPORT_NAME = "ProcessViewer"
QML_IMPORT_MAJOR_VERSION = 1

_STRIDE = 24  # 6 float32 = 24바이트


@QmlElement
class ProcessGeometry(QQuick3DGeometry):
    """core.mesh.MeshData를 받아 GPU 버퍼로 주입하는 지오메트리."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._configure_attributes()

    def _configure_attributes(self) -> None:
        """정점 버퍼의 데이터 배치를 QtQuick3D에 알려준다."""
        self.clear()
        self.setStride(_STRIDE)
        self.setPrimitiveType(QQuick3DGeometry.PrimitiveType.Triangles)
        self.addAttribute(
            QQuick3DGeometry.Attribute.PositionSemantic, 0,
            QQuick3DGeometry.Attribute.ComponentType.F32Type,
        )
        self.addAttribute(
            QQuick3DGeometry.Attribute.NormalSemantic, 12,
            QQuick3DGeometry.Attribute.ComponentType.F32Type,
        )
        self.addAttribute(
            QQuick3DGeometry.Attribute.IndexSemantic, 0,
            QQuick3DGeometry.Attribute.ComponentType.U32Type,
        )

    def set_mesh(self, mesh: MeshData) -> None:
        """메시 교체. 빈 메시면 아무것도 그리지 않는다."""
        self._configure_attributes()
        if mesh.vertex_count > 0:
            self.setVertexData(QByteArray(mesh.vertex_data))
            self.setIndexData(QByteArray(mesh.index_data))
            self.setBounds(QVector3D(*mesh.bounds_min), QVector3D(*mesh.bounds_max))
        self.update()  # QtQuick3D에 "지오메트리 바뀜" 통지 → 다음 프레임 반영
