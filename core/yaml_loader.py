"""YAML 공정 정의 파일 로더.

[교육 노트] 좌표계 변환은 여기 한 곳에서만 일어난다.
- YAML: z-up (반도체 공정 문서 관례 — z가 적층/높이 방향)
- QtQuick3D: y-up (화면 위쪽이 +y)
로더에서 (x, y, z) → (x, z, y)로 성분을 교환해 이후의 모든 코드
(불리언 연산, 메시 생성, 렌더링)는 y-up 세계만 알면 된다.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

from core.model import AABB, Action, Step


class ProcessFileError(Exception):
    """YAML 공정 파일이 잘못되었을 때. 메시지는 유저에게 그대로 보여준다."""


@dataclass(frozen=True)
class MaterialSpec:
    """재질의 렌더링 속성."""

    color: str = "#cccccc"
    opacity: float = 1.0


@dataclass(frozen=True)
class ProcessDefinition:
    """파싱이 끝난 공정 전체."""

    name: str
    steps: list[Step] = field(default_factory=list)
    materials: dict[str, MaterialSpec] = field(default_factory=dict)


def _parse_box(raw: object, where: str) -> AABB:
    """YAML의 {min: [x,y,z], max: [x,y,z]}를 y-up AABB로 변환."""
    if not isinstance(raw, dict) or "min" not in raw or "max" not in raw:
        raise ProcessFileError(f"{where}: box는 min/max 리스트를 가져야 합니다")
    try:
        mn = [float(v) for v in raw["min"]]
        mx = [float(v) for v in raw["max"]]
    except (TypeError, ValueError) as e:
        raise ProcessFileError(f"{where}: box 좌표는 숫자여야 합니다 ({e})") from e
    if len(mn) != 3 or len(mx) != 3:
        raise ProcessFileError(f"{where}: box min/max는 [x, y, z] 3개 값이어야 합니다")
    for i, axis in enumerate("xyz"):
        if mn[i] >= mx[i]:
            raise ProcessFileError(
                f"{where}: box의 {axis}축 min({mn[i]})이 max({mx[i]})보다 크거나 같습니다"
            )
    # z-up → y-up: (x, y, z) → (x, z, y)
    return AABB((mn[0], mn[2], mn[1]), (mx[0], mx[2], mx[1]))


def _parse_step(raw: object, index: int) -> Step:
    where = f"steps[{index}]"
    if not isinstance(raw, dict):
        raise ProcessFileError(f"{where}: 스텝은 매핑(dict)이어야 합니다")

    name = raw.get("name")
    if not name or not isinstance(name, str):
        raise ProcessFileError(f"{where}: name이 필요합니다")
    where = f"steps[{index}] ({name})"

    action_raw = raw.get("action")
    try:
        action = Action(action_raw)
    except ValueError:
        raise ProcessFileError(
            f"{where}: 알 수 없는 action '{action_raw}' — deposit 또는 etch만 가능합니다"
        ) from None

    material = raw.get("material")
    if action is Action.DEPOSIT and not material:
        raise ProcessFileError(f"{where}: deposit 스텝에는 material이 필요합니다")

    box = _parse_box(raw.get("box"), where)
    return Step(name=name, action=action, box=box, material=material)


def load_process(path: str | Path) -> ProcessDefinition:
    """공정 YAML 파일을 읽어 검증된 ProcessDefinition으로 반환."""
    path = Path(path)
    if not path.exists():
        raise ProcessFileError(f"파일을 찾을 수 없습니다: {path}")
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise ProcessFileError(f"YAML 문법 오류: {e}") from e

    if not isinstance(data, dict):
        raise ProcessFileError("최상위는 매핑(dict)이어야 합니다")

    raw_steps = data.get("steps")
    if not isinstance(raw_steps, list) or not raw_steps:
        raise ProcessFileError("steps 리스트가 비어있거나 없습니다")
    steps = [_parse_step(s, i) for i, s in enumerate(raw_steps)]

    materials: dict[str, MaterialSpec] = {}
    for mat_name, spec in (data.get("materials") or {}).items():
        spec = spec or {}
        materials[mat_name] = MaterialSpec(
            color=str(spec.get("color", "#cccccc")),
            opacity=float(spec.get("opacity", 1.0)),
        )

    # deposit 스텝이 참조하는 재질이 정의되어 있는지 확인
    for step in steps:
        if step.material and step.material not in materials:
            raise ProcessFileError(
                f"스텝 '{step.name}'의 재질 '{step.material}'이 materials에 정의되지 않았습니다"
            )

    return ProcessDefinition(
        name=str(data.get("name", path.stem)),
        steps=steps,
        materials=materials,
    )
