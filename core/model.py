"""데이터 모델: AABB, Piece, Step.

[교육 노트] AABB (Axis-Aligned Bounding Box)
- 각 면이 x/y/z 축에 수직인 직육면체. min 꼭짓점과 max 꼭짓점 두 점만으로
  완전히 표현된다.
- 축에 정렬되어 있기 때문에 교집합·차집합 같은 불리언 연산이
  "축별 구간(interval) 비교"만으로 계산된다. 임의 방향 도형이라면 훨씬
  복잡한 CSG 알고리즘이 필요하지만, 반도체 공정처럼 층을 쌓고 파내는
  구조는 AABB만으로 충분히 표현할 수 있다.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

# 부동소수점 비교 허용 오차.
# 좌표 연산 결과가 5.0000000001처럼 미세하게 어긋나도 같은 평면으로 취급한다.
EPSILON = 1e-9

Vec3 = tuple[float, float, float]


@dataclass(frozen=True)
class AABB:
    """축 정렬 박스. min의 각 성분은 max보다 작아야 유효하다."""

    min: Vec3
    max: Vec3

    def is_valid(self) -> bool:
        """세 축 모두 두께가 EPSILON보다 큰가? (두께 0인 퇴화 박스 걸러내기)"""
        return all(self.max[i] - self.min[i] > EPSILON for i in range(3))

    def volume(self) -> float:
        return (
            (self.max[0] - self.min[0])
            * (self.max[1] - self.min[1])
            * (self.max[2] - self.min[2])
        )

    def intersection(self, other: AABB) -> AABB | None:
        """두 박스의 교집합. 겹치지 않으면 None.

        [교육 노트] 축별로 구간 [min, max]의 겹침을 구하면 된다.
        세 축 모두 겹쳐야 3D에서 실제로 겹치는 것이다.
        """
        lo = tuple(max(self.min[i], other.min[i]) for i in range(3))
        hi = tuple(min(self.max[i], other.max[i]) for i in range(3))
        box = AABB(lo, hi)
        return box if box.is_valid() else None

    def intersects(self, other: AABB) -> bool:
        return self.intersection(other) is not None


class Action(Enum):
    """공정 스텝의 종류.

    - DEPOSIT(증착): 재료를 쌓는다. 단, 이미 차 있는 공간은 침범할 수 없다.
    - ETCH(식각): 지정한 영역의 재료를 깎아낸다. 재질과 무관하게 전부 제거.
    """

    DEPOSIT = "deposit"
    ETCH = "etch"


@dataclass(frozen=True)
class Piece:
    """씬을 구성하는 최소 단위 — 재질이 지정된 AABB 한 조각.

    불리언 연산을 거치면 하나의 증착 스텝이 여러 Piece로 쪼개질 수 있다.
    """

    box: AABB
    material: str


@dataclass(frozen=True)
class Step:
    """YAML에 정의된 공정 스텝 하나."""

    name: str
    action: Action
    box: AABB
    material: str | None = None  # ETCH는 재질이 필요 없다
