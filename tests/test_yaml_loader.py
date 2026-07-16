"""YAML 로더·씬 빌더 테스트 (z-up → y-up 변환 포함)."""

from pathlib import Path

import pytest

from core.model import Action
from core.scene_builder import build_scene, group_by_material
from core.yaml_loader import ProcessFileError, load_process

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def write_yaml(tmp_path, text) -> Path:
    p = tmp_path / "proc.yaml"
    p.write_text(text, encoding="utf-8")
    return p


def test_load_sample_process():
    proc = load_process(PROJECT_ROOT / "process.yaml")
    assert proc.name == "Semiconductor Process Demo"
    assert len(proc.steps) == 9
    assert proc.steps[0].action is Action.DEPOSIT
    assert proc.steps[2].action is Action.ETCH
    assert set(proc.materials) == {"silicon", "oxide", "oxide2", "metal"}
    assert proc.materials["oxide"].opacity == pytest.approx(0.55)


def test_zup_to_yup_conversion(tmp_path):
    # YAML의 z(높이) 값이 로드 후 y 성분으로 와야 한다
    p = write_yaml(tmp_path, """
name: t
steps:
  - name: s
    action: deposit
    material: m
    box: { min: [1, 2, 3], max: [10, 20, 30] }
materials:
  m: { color: "#fff" }
""")
    step = load_process(p).steps[0]
    assert step.box.min == (1, 3, 2)   # (x, z, y)
    assert step.box.max == (10, 30, 20)


@pytest.mark.parametrize("body, msg", [
    ("steps: []", "steps"),
    ("""
steps:
  - name: s
    action: sputter
    box: { min: [0,0,0], max: [1,1,1] }
""", "action"),
    ("""
steps:
  - name: s
    action: deposit
    box: { min: [0,0,0], max: [1,1,1] }
""", "material"),
    ("""
steps:
  - name: s
    action: etch
    box: { min: [5,0,0], max: [1,1,1] }
""", "min"),
    ("""
steps:
  - name: s
    action: deposit
    material: unknown_mat
    box: { min: [0,0,0], max: [1,1,1] }
""", "unknown_mat"),
])
def test_invalid_yaml_raises_clear_error(tmp_path, body, msg):
    p = write_yaml(tmp_path, "name: t\n" + body)
    with pytest.raises(ProcessFileError, match=msg):
        load_process(p)


def test_build_scene_full_sample():
    """샘플 공정 전체를 실행해 물리적으로 말이 되는지 부피로 검증."""
    proc = load_process(PROJECT_ROOT / "process.yaml")

    # 스텝 0개 = 빈 씬
    assert build_scene(proc.steps, 0) == []

    # 스텝 4 (Metal Fill)까지: 직사각형 트렌치(60×30, 산화막 관통 + 실리콘 10 깊이 = 높이 25)가
    # metal로 정확히 채워짐
    pieces = build_scene(proc.steps, 4)
    groups = group_by_material(pieces)
    metal_vol = sum(b.volume() for b in groups["metal"])
    assert metal_vol == pytest.approx(60 * 30 * 25)

    # 스텝 3 (Trench Etch)까지: 실리콘도 깎여 있어야 한다 (기판 관통 확인)
    pieces3 = build_scene(proc.steps, 3)
    si_vol = sum(b.volume() for b in group_by_material(pieces3)["silicon"])
    assert si_vol == pytest.approx(100 * 100 * 20 - 60 * 30 * 10)

    # 전체 실행: 조각들이 서로 겹치지 않아야 한다
    import itertools
    pieces = build_scene(proc.steps)
    for a, b in itertools.combinations(pieces, 2):
        assert not a.box.intersects(b.box)

    # Top Metal Line까지 끝나면 네 재질이 모두 존재
    assert set(group_by_material(pieces)) == {"silicon", "oxide", "oxide2", "metal"}
