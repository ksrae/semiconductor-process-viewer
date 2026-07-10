"""불리언 연산 단위 테스트.

핵심 성질:
1. subtract 결과 조각들은 서로 겹치지 않는다
2. 조각 부피의 합 == 원본 부피 − 교집합 부피 (부피 보존)
3. deposit은 기존 도형을 절대 침범하지 않는다 (먼저 생긴 도형 우선)
4. etch는 재질 불문 모든 조각을 깎는다
"""

import itertools

import pytest

from core.boolean_ops import deposit, etch, subtract
from core.model import AABB, Piece


def box(x0, y0, z0, x1, y1, z1) -> AABB:
    return AABB((x0, y0, z0), (x1, y1, z1))


def total_volume(boxes) -> float:
    return sum(b.volume() for b in boxes)


def assert_no_overlap(boxes):
    for a, b in itertools.combinations(boxes, 2):
        assert not a.intersects(b), f"조각이 서로 겹침: {a} vs {b}"


# ---------- subtract ----------

def test_no_intersection_returns_original():
    a = box(0, 0, 0, 10, 10, 10)
    b = box(20, 20, 20, 30, 30, 30)
    assert subtract(a, b) == [a]


def test_touching_faces_do_not_intersect():
    # 면이 맞닿기만 한 경우(두께 0 교집합)는 겹침이 아니다
    a = box(0, 0, 0, 10, 10, 10)
    b = box(10, 0, 0, 20, 10, 10)
    assert subtract(a, b) == [a]


def test_b_fully_contains_a():
    a = box(2, 2, 2, 8, 8, 8)
    b = box(0, 0, 0, 10, 10, 10)
    assert subtract(a, b) == []


def test_b_inside_a_produces_6_pieces():
    # b가 a 내부에 완전히 들어 있으면 정확히 6조각(상하좌우앞뒤)
    a = box(0, 0, 0, 10, 10, 10)
    b = box(4, 4, 4, 6, 6, 6)
    pieces = subtract(a, b)
    assert len(pieces) == 6
    assert_no_overlap(pieces)
    assert total_volume(pieces) == pytest.approx(1000 - 8)


def test_partial_overlap_corner():
    # 모서리를 관통하는 부분 겹침 → 3조각
    a = box(0, 0, 0, 10, 10, 10)
    b = box(5, 5, 5, 15, 15, 15)
    pieces = subtract(a, b)
    assert len(pieces) == 3
    assert_no_overlap(pieces)
    assert total_volume(pieces) == pytest.approx(1000 - 125)


def test_through_hole():
    # b가 a를 한 축 방향으로 완전히 관통 (트렌치 식각 형태) → 4조각
    a = box(0, 0, 0, 10, 10, 10)
    b = box(4, 4, -1, 6, 6, 11)
    pieces = subtract(a, b)
    assert len(pieces) == 4
    assert_no_overlap(pieces)
    assert total_volume(pieces) == pytest.approx(1000 - 2 * 2 * 10)


def test_volume_conservation_property():
    # 무작위에 가까운 다양한 조합에서 부피 보존 성질 확인
    cases = [
        (box(0, 0, 0, 10, 10, 10), box(-5, -5, -5, 5, 5, 5)),
        (box(0, 0, 0, 10, 10, 10), box(3, -1, 2, 7, 11, 8)),
        (box(1, 2, 3, 9, 8, 7), box(0, 0, 0, 5, 5, 5)),
        (box(0, 0, 0, 100, 100, 20), box(40, 40, 10, 60, 60, 30)),
    ]
    for a, b in cases:
        pieces = subtract(a, b)
        inter = a.intersection(b)
        expected = a.volume() - (inter.volume() if inter else 0.0)
        assert total_volume(pieces) == pytest.approx(expected)
        assert_no_overlap(pieces)


# ---------- deposit ----------

def test_deposit_on_empty_scene():
    b = box(0, 0, 0, 10, 10, 10)
    result = deposit([], b, "silicon")
    assert result == [Piece(b, "silicon")]


def test_deposit_cannot_overwrite_existing():
    # 기존 도형과 완전히 겹치는 증착 → 아무것도 추가되지 않음
    base = Piece(box(0, 0, 0, 10, 10, 10), "silicon")
    result = deposit([base], box(2, 2, 2, 8, 8, 8), "oxide")
    assert result == [base]


def test_deposit_fills_only_empty_space():
    # 절반이 기존 도형과 겹치는 증착 → 겹치지 않는 절반만 추가
    base = Piece(box(0, 0, 0, 10, 10, 10), "silicon")
    result = deposit([base], box(0, 0, 5, 10, 10, 15), "oxide")
    added = [p for p in result if p.material == "oxide"]
    assert base in result
    assert total_volume([p.box for p in added]) == pytest.approx(10 * 10 * 5)


def test_deposit_fills_etched_trench():
    # 식각으로 파인 홈에 증착하면 홈 부분만 채워진다 (via fill 시나리오)
    pieces = [Piece(box(0, 0, 0, 10, 10, 10), "silicon")]
    pieces = etch(pieces, box(4, 4, 5, 6, 6, 10))
    pieces = deposit(pieces, box(4, 4, 5, 6, 6, 10), "metal")
    metal = [p for p in pieces if p.material == "metal"]
    assert total_volume([p.box for p in metal]) == pytest.approx(2 * 2 * 5)
    # 전체 부피는 원래 박스와 동일해야 한다 (홈을 정확히 다시 채움)
    assert total_volume([p.box for p in pieces]) == pytest.approx(1000)


# ---------- etch ----------

def test_etch_removes_from_all_materials():
    pieces = [
        Piece(box(0, 0, 0, 10, 10, 5), "silicon"),
        Piece(box(0, 0, 5, 10, 10, 10), "oxide"),
    ]
    result = etch(pieces, box(4, 4, 2, 6, 6, 8))
    # 두 재질 모두 깎였는지 부피로 확인
    si = total_volume([p.box for p in result if p.material == "silicon"])
    ox = total_volume([p.box for p in result if p.material == "oxide"])
    assert si == pytest.approx(500 - 2 * 2 * 3)
    assert ox == pytest.approx(500 - 2 * 2 * 3)
    assert_no_overlap([p.box for p in result])


def test_etch_no_effect_outside():
    pieces = [Piece(box(0, 0, 0, 10, 10, 10), "silicon")]
    result = etch(pieces, box(50, 50, 50, 60, 60, 60))
    assert result == pieces
