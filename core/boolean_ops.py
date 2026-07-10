"""AABB 불리언 연산: 차집합(subtract), 증착(deposit), 식각(etch).

[교육 노트] 박스에서 박스를 빼면 어떤 모양이 남을까?
결과는 일반적으로 박스가 아니지만, 축에 정렬된 박스끼리라면
"남는 부분을 최대 6개의 작은 박스로 조각내기"가 가능하다.

    ┌───────────┐            겹친 부분(교집합)을 기준으로
    │     A     │            X축 왼/오른쪽 → 최대 2조각
    │   ┌───┐   │            Y축 아래/위   → 최대 2조각
    │   │A∩B│   │            Z축 앞/뒤     → 최대 2조각
    │   └───┘   │            ─────────────────────────
    └───────────┘            합계 최대 6조각, 서로 겹치지 않음

축 순서(X→Y→Z)로 한 축씩 "교집합 바깥 부분"을 잘라내고,
남은 영역을 다음 축으로 넘기는 방식이라 조각끼리 절대 겹치지 않는다.
"""

from __future__ import annotations

from core.model import AABB, Piece


def subtract(a: AABB, b: AABB) -> list[AABB]:
    """a - b: a에서 b와 겹치는 부분을 제거하고 남는 조각들(최대 6개)을 반환."""
    inter = a.intersection(b)
    if inter is None:
        return [a]  # 겹치지 않으면 a 그대로

    pieces: list[AABB] = []
    # remaining: 아직 조각내지 않은 영역. 처음엔 a 전체에서 시작해
    # 축을 하나 처리할 때마다 교집합 구간 안쪽으로 좁혀 들어간다.
    lo = list(a.min)
    hi = list(a.max)

    for axis in range(3):
        # 교집합보다 작은 쪽 (X축이라면 왼쪽 슬랩)
        if lo[axis] < inter.min[axis]:
            piece_hi = hi.copy()
            piece_hi[axis] = inter.min[axis]
            piece = AABB(tuple(lo), tuple(piece_hi))
            if piece.is_valid():
                pieces.append(piece)
        # 교집합보다 큰 쪽 (X축이라면 오른쪽 슬랩)
        if inter.max[axis] < hi[axis]:
            piece_lo = lo.copy()
            piece_lo[axis] = inter.max[axis]
            piece = AABB(tuple(piece_lo), tuple(hi))
            if piece.is_valid():
                pieces.append(piece)
        # 이 축은 교집합 구간으로 좁히고 다음 축으로
        lo[axis] = inter.min[axis]
        hi[axis] = inter.max[axis]

    # 루프가 끝나면 remaining == 교집합(빼려는 부분)이므로 버린다.
    return pieces


def subtract_all(boxes: list[AABB], cut: AABB) -> list[AABB]:
    """여러 박스 각각에서 cut을 뺀 결과를 평탄화해 반환."""
    result: list[AABB] = []
    for box in boxes:
        result.extend(subtract(box, cut))
    return result


def deposit(existing: list[Piece], new_box: AABB, material: str) -> list[Piece]:
    """증착: 새 박스는 '빈 공간'만 채울 수 있다.

    [교육 노트] 먼저 생긴 도형이 항상 우선이다.
    새 박스에서 기존 모든 조각을 차례로 빼고, 남은 부분만 새 재질로 추가한다.
    """
    remains = [new_box]
    for piece in existing:
        remains = subtract_all(remains, piece.box)
        if not remains:  # 새 박스가 전부 가려졌으면 조기 종료
            break
    return existing + [Piece(box, material) for box in remains]


def etch(existing: list[Piece], etch_box: AABB) -> list[Piece]:
    """식각: 모든 기존 조각에서 etch 영역을 깎아낸다. 재질 불문."""
    result: list[Piece] = []
    for piece in existing:
        for box in subtract(piece.box, etch_box):
            result.append(Piece(box, piece.material))
    return result
