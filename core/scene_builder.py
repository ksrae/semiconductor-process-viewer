"""스텝 목록을 순서대로 적용해 씬(조각 목록)을 만든다.

[교육 노트] "스텝 N까지의 결과"는 항상 처음(빈 씬)부터 재계산한다.
스텝 수십 개 × 조각 수십 개 규모에서 AABB 연산은 마이크로초 단위라
캐시 없이도 충분히 빠르고, 코드가 단순해진다.
"""

from __future__ import annotations

from collections import defaultdict

from core.boolean_ops import deposit, etch
from core.model import AABB, Action, Piece, Step


def build_scene(steps: list[Step], count: int | None = None) -> list[Piece]:
    """앞에서부터 count개의 스텝을 적용한 결과 조각 목록.

    count가 None이면 전체 스텝을 적용한다. count=0이면 빈 씬.
    """
    if count is None:
        count = len(steps)
    pieces: list[Piece] = []
    for step in steps[:count]:
        if step.action is Action.DEPOSIT:
            assert step.material is not None  # yaml_loader가 보장
            pieces = deposit(pieces, step.box, step.material)
        else:
            pieces = etch(pieces, step.box)
    return pieces


def group_by_material(pieces: list[Piece]) -> dict[str, list[AABB]]:
    """조각들을 재질별로 묶는다 — 재질당 메시 1개를 만들기 위한 전 단계."""
    groups: dict[str, list[AABB]] = defaultdict(list)
    for piece in pieces:
        groups[piece.material].append(piece.box)
    return dict(groups)
