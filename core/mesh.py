"""AABB 조각들 → 렌더링용 삼각형 메시 (내부 면 제거 포함).

[교육 노트] 3D 메시의 기본기
- GPU는 '삼각형'만 그린다. 박스도 결국 삼각형 12개(면 6개 × 2)다.
- 정점(vertex) = 위치 3개(float) + 법선 3개(float) = 24바이트.
  법선(normal)은 면이 향하는 방향으로, 조명 계산(음영)에 쓰인다.
- 같은 꼭짓점이라도 만나는 면마다 법선이 다르므로 정점을 공유할 수 없다.
  → 박스 하나 = 면 6개 × 정점 4개 = 정점 24개.
- 인덱스(index) = 정점 배열에서 삼각형을 구성할 번호 3개씩.

[교육 노트] 내부 면 제거 (핵심 알고리즘)
불리언 연산 후 같은 재질의 조각들이 서로 맞닿아 있으면, 맞닿은 면은
도형 '내부'라 보일 필요가 없다. 반투명 재질이라면 내부 면이 비쳐 보여
지저분한 아티팩트가 된다.

원리: 같은 평면 위에서 법선이 서로 반대인 두 면이 겹치는 영역은 내부다.
  ┌─────┬─────┐   왼쪽 박스의 +x면과 오른쪽 박스의 -x면이
  │  A  →←  B  │   같은 평면에서 겹침 → 겹친 부분을 양쪽에서 제거
  └─────┴─────┘
주의: 두 면이 '부분적으로만' 겹칠 수 있다(크기가 다른 조각이 인접).
따라서 면 전체를 지우는 게 아니라, 2D 사각형 차집합으로 겹친 영역만
도려낸다. 3D AABB 차집합과 같은 슬라이스 방식의 2D 버전이다.
"""

from __future__ import annotations

import struct
from collections import defaultdict
from dataclasses import dataclass

from core.model import AABB, Vec3

# 부동소수점 좌표를 평면 그룹핑 키로 쓸 때의 반올림 자릿수
_PLANE_DECIMALS = 6

# 법선 축(axis)에 대한 나머지 두 축 (u, v)
_UV_AXES = {0: (1, 2), 1: (0, 2), 2: (0, 1)}

# e_u × e_v = factor * e_axis  (오른손 좌표계 외적)
#   axis 0: ŷ×ẑ=+x̂ → +1, axis 1: x̂×ẑ=-ŷ → -1, axis 2: x̂×ŷ=+ẑ → +1
_CROSS_FACTOR = {0: +1.0, 1: -1.0, 2: +1.0}


@dataclass(frozen=True)
class Rect2D:
    """평면 위의 축 정렬 사각형. (u, v)는 법선 축을 제외한 두 축."""

    u0: float
    v0: float
    u1: float
    v1: float

    def is_valid(self, eps: float = 1e-9) -> bool:
        return self.u1 - self.u0 > eps and self.v1 - self.v0 > eps

    def area(self) -> float:
        return (self.u1 - self.u0) * (self.v1 - self.v0)

    def intersection(self, o: Rect2D) -> Rect2D | None:
        r = Rect2D(
            max(self.u0, o.u0), max(self.v0, o.v0),
            min(self.u1, o.u1), min(self.v1, o.v1),
        )
        return r if r.is_valid() else None


@dataclass(frozen=True)
class Face:
    """한 평면 위의 사각형 면. axis 방향(sign)의 법선을 가진다."""

    axis: int      # 법선 축: 0=x, 1=y, 2=z
    plane: float   # 평면의 축 좌표
    sign: float    # 법선 방향: +1 / -1
    rect: Rect2D   # 평면 위 (u, v) 사각형


def subtract_rect(a: Rect2D, b: Rect2D) -> list[Rect2D]:
    """2D 차집합: a - b → 겹치지 않는 최대 4조각. (3D subtract의 2D 버전)"""
    inter = a.intersection(b)
    if inter is None:
        return [a]
    pieces: list[Rect2D] = []
    # u축: 교집합의 왼쪽/오른쪽
    if a.u0 < inter.u0:
        pieces.append(Rect2D(a.u0, a.v0, inter.u0, a.v1))
    if inter.u1 < a.u1:
        pieces.append(Rect2D(inter.u1, a.v0, a.u1, a.v1))
    # v축: 남은 가운데 기둥에서 아래/위
    if a.v0 < inter.v0:
        pieces.append(Rect2D(inter.u0, a.v0, inter.u1, inter.v0))
    if inter.v1 < a.v1:
        pieces.append(Rect2D(inter.u0, inter.v1, inter.u1, a.v1))
    return [p for p in pieces if p.is_valid()]


def _box_faces(box: AABB) -> list[Face]:
    """박스 하나의 6개 면을 Face로 분해."""
    faces = []
    for axis in range(3):
        u, v = _UV_AXES[axis]
        rect = Rect2D(box.min[u], box.min[v], box.max[u], box.max[v])
        faces.append(Face(axis, box.min[axis], -1.0, rect))  # min 쪽 면은 바깥(-) 방향
        faces.append(Face(axis, box.max[axis], +1.0, rect))  # max 쪽 면은 바깥(+) 방향
    return faces


def visible_faces(boxes: list[AABB]) -> list[Face]:
    """모든 박스의 면을 모아 내부 면(마주보고 겹치는 영역)을 상쇄한 결과.

    같은 평면(축+좌표) 위에서:
    - 법선이 반대인 면끼리 겹치는 영역 = 내부 → 양쪽 모두에서 도려냄
    - 같은 방향 면끼리는 겹칠 수 없음 (조각들이 서로 겹치지 않으므로)
    """
    # 1. 평면별 그룹핑 — 부동소수점 오차를 흡수하기 위해 반올림한 좌표를 키로
    groups: dict[tuple[int, float], list[Face]] = defaultdict(list)
    for box in boxes:
        for face in _box_faces(box):
            groups[(face.axis, round(face.plane, _PLANE_DECIMALS))].append(face)

    result: list[Face] = []
    for (axis, plane), faces in groups.items():
        pos = [f.rect for f in faces if f.sign > 0]
        neg = [f.rect for f in faces if f.sign < 0]
        # 2. 반대 방향 면들의 원본 집합을 서로에게서 차감
        for sign, mine, others in ((+1.0, pos, neg), (-1.0, neg, pos)):
            for rect in mine:
                remains = [rect]
                for other in others:
                    remains = [r2 for r in remains for r2 in subtract_rect(r, other)]
                    if not remains:
                        break
                result.extend(Face(axis, plane, sign, r) for r in remains)
    return result


@dataclass(frozen=True)
class MeshData:
    """QQuick3DGeometry에 그대로 주입할 수 있는 바이너리 메시."""

    vertex_data: bytes   # (x,y,z, nx,ny,nz) float32 × 정점 수 — stride 24바이트
    index_data: bytes    # uint32 × 인덱스 수 (삼각형당 3개)
    vertex_count: int
    index_count: int
    bounds_min: Vec3
    bounds_max: Vec3


_EMPTY_MESH = MeshData(b"", b"", 0, 0, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))


def build_mesh(boxes: list[AABB]) -> MeshData:
    """같은 재질의 박스 조각들 → 내부 면이 제거된 삼각형 메시."""
    faces = visible_faces(boxes)
    if not faces:
        return _EMPTY_MESH

    vertices = bytearray()
    indices = bytearray()
    vertex_count = 0

    for face in faces:
        u_axis, v_axis = _UV_AXES[face.axis]
        normal = [0.0, 0.0, 0.0]
        normal[face.axis] = face.sign

        # 사각형의 네 모서리를 (u,v) 평면에서 반시계로 나열
        r = face.rect
        corners_uv = [(r.u0, r.v0), (r.u1, r.v0), (r.u1, r.v1), (r.u0, r.v1)]

        # [교육 노트] 와인딩(winding) 순서
        # GPU는 삼각형 정점이 화면에서 반시계(CCW)로 감기면 '앞면'으로 본다.
        # 위 나열 순서는 e_u × e_v 방향(= _CROSS_FACTOR * e_axis)에서 봤을 때
        # CCW이므로, 실제 법선 방향과 다르면 순서를 뒤집는다.
        if face.sign * _CROSS_FACTOR[face.axis] < 0:
            corners_uv.reverse()

        for u, v in corners_uv:
            pos = [0.0, 0.0, 0.0]
            pos[face.axis] = face.plane
            pos[u_axis] = u
            pos[v_axis] = v
            vertices += struct.pack("<6f", *pos, *normal)

        # 사각형 → 삼각형 2개 (0-1-2, 0-2-3)
        base = vertex_count
        indices += struct.pack("<6I", base, base + 1, base + 2, base, base + 2, base + 3)
        vertex_count += 4

    mins = tuple(min(b.min[i] for b in boxes) for i in range(3))
    maxs = tuple(max(b.max[i] for b in boxes) for i in range(3))
    return MeshData(
        vertex_data=bytes(vertices),
        index_data=bytes(indices),
        vertex_count=vertex_count,
        index_count=vertex_count // 4 * 6,
        bounds_min=mins,
        bounds_max=maxs,
    )
