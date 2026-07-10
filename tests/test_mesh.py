"""메시 생성·내부 면 제거 단위 테스트.

핵심 검증:
1. 단일 박스 = 정점 24개 / 인덱스 36개 (스펙 명시 수치)
2. 맞닿은 두 박스 → 공유 면이 사라진다
3. 부분 겹침 → 겹친 영역만 도려내진다
4. 와인딩: 모든 삼각형의 기하학적 법선 == 저장된 법선 (조명·컬링 정확성)
"""

import struct

import pytest

from core.mesh import Rect2D, build_mesh, subtract_rect, visible_faces
from core.model import AABB


def box(x0, y0, z0, x1, y1, z1) -> AABB:
    return AABB((x0, y0, z0), (x1, y1, z1))


def faces_on_plane(faces, axis, plane):
    return [f for f in faces if f.axis == axis and f.plane == pytest.approx(plane)]


def total_area(faces) -> float:
    return sum(f.rect.area() for f in faces)


# ---------- 2D 차집합 ----------

def test_subtract_rect_inner_hole():
    a = Rect2D(0, 0, 10, 10)
    b = Rect2D(4, 4, 6, 6)
    pieces = subtract_rect(a, b)
    assert len(pieces) == 4
    assert sum(p.area() for p in pieces) == pytest.approx(100 - 4)


def test_subtract_rect_no_overlap():
    a = Rect2D(0, 0, 10, 10)
    assert subtract_rect(a, Rect2D(20, 20, 30, 30)) == [a]


# ---------- 단일 박스 ----------

def test_single_box_vertex_and_index_count():
    mesh = build_mesh([box(0, 0, 0, 10, 10, 10)])
    assert mesh.vertex_count == 24            # 6면 × 4정점
    assert mesh.index_count == 36             # 6면 × 삼각형 2개 × 3
    assert len(mesh.vertex_data) == 24 * 24   # 정점당 24바이트 (6 float)
    assert len(mesh.index_data) == 36 * 4     # uint32
    assert mesh.bounds_min == (0, 0, 0)
    assert mesh.bounds_max == (10, 10, 10)


def test_single_box_surface_area():
    faces = visible_faces([box(0, 0, 0, 10, 10, 10)])
    assert total_area(faces) == pytest.approx(600)


# ---------- 내부 면 제거 ----------

def test_adjacent_equal_boxes_cancel_shared_face():
    # 같은 크기 두 박스가 x=10에서 맞닿음 → 공유 면 완전 소멸
    a = box(0, 0, 0, 10, 10, 10)
    b = box(10, 0, 0, 20, 10, 10)
    faces = visible_faces([a, b])
    assert faces_on_plane(faces, axis=0, plane=10) == []
    # 남는 면적 = 두 박스 총면적 1200 − 내부 면 2×100
    assert total_area(faces) == pytest.approx(1000)


def test_partial_overlap_removes_only_shared_region():
    # 작은 박스가 큰 박스 옆면에 부분적으로 붙은 경우
    a = box(0, 0, 0, 10, 10, 10)
    b = box(10, 2, 0, 20, 8, 10)  # y 방향으로 6만 겹침
    faces = visible_faces([a, b])
    shared = faces_on_plane(faces, axis=0, plane=10)
    # a의 +x면(100)에서 겹친 60만 제거 → 40 남고, b의 -x면은 전부 소멸
    assert total_area(shared) == pytest.approx(40)
    assert all(f.sign > 0 for f in shared)


def test_stacked_boxes_from_etch_scenario():
    # 식각 후 남은 ㄷ자 조각들처럼, 여러 조각이 이웃할 때 총면적이 맞는지
    # 10×10×10에서 가운데 위쪽 홈(4..6, 4..6, 5..10)을 판 모양을 손으로 구성
    from core.boolean_ops import subtract
    pieces = subtract(box(0, 0, 0, 10, 10, 10), box(4, 4, 5, 6, 6, 10))
    faces = visible_faces(pieces)
    # 겉면적: 원래 600 − 위쪽 구멍 입구 4  + 홈 내부 벽면 (4면 × 2×5) + 홈 바닥 4
    assert total_area(faces) == pytest.approx(600 - 4 + 40 + 4)


# ---------- 와인딩/법선 일치 ----------

def test_triangle_geometric_normal_matches_stored_normal():
    mesh = build_mesh([box(0, 0, 0, 10, 10, 10)])
    verts = struct.unpack(f"<{mesh.vertex_count * 6}f", mesh.vertex_data)
    idx = struct.unpack(f"<{mesh.index_count}I", mesh.index_data)

    def vpos(i):
        return verts[i * 6 : i * 6 + 3]

    def vnorm(i):
        return verts[i * 6 + 3 : i * 6 + 6]

    for t in range(0, len(idx), 3):
        i0, i1, i2 = idx[t : t + 3]
        p0, p1, p2 = vpos(i0), vpos(i1), vpos(i2)
        e1 = [p1[k] - p0[k] for k in range(3)]
        e2 = [p2[k] - p0[k] for k in range(3)]
        cross = [
            e1[1] * e2[2] - e1[2] * e2[1],
            e1[2] * e2[0] - e1[0] * e2[2],
            e1[0] * e2[1] - e1[1] * e2[0],
        ]
        n = vnorm(i0)
        dot = sum(cross[k] * n[k] for k in range(3))
        assert dot > 0, f"삼각형 {t // 3}의 와인딩이 법선과 불일치"


def test_empty_input():
    mesh = build_mesh([])
    assert mesh.vertex_count == 0
    assert mesh.index_count == 0
