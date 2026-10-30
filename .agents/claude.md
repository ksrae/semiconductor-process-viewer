# claude.md — Project Guide for AI Agents

Semiconductor Process Simulator: a PySide6 + QtQuick3D viewer that replays YAML
process steps (Deposit/Etch) in 3D. Dual purpose: interview submission +
educational material.

## Documentation Map (.agents system)

| Document | Contents |
|----------|----------|
| [design.md](design.md) | Design of the current code — architecture, algorithms, data flow |
| [planning.md](planning.md) | **Serves as plan.md** — planning doc (requirements, milestones, risks) |
| [skills.md](skills.md) | Recipes for recurring tasks (run, test, add steps/materials, build) |

## Common Commands

```bash
source .venv/bin/activate        # virtualenv (PySide6 6.11, Python 3.14)
python main.py                   # run the app (default: process.yaml)
python main.py other.yaml        # run with a different process file
python -m pytest tests/          # full test suite (core/ logic, no GUI needed)
pyinstaller --noconfirm SemiconductorProcessViewer.spec   # build standalone executable
```

## Architecture at a Glance

```
process.yaml → core/yaml_loader (validation, z-up→y-up) → List[Step]
  → bridge/controller (sole state owner)
  → core/scene_builder (cumulative step application) → AABB pieces per material
  → core/mesh (interior-face removal + triangulation) → binary buffers
  → bridge/geometry (QQuick3DGeometry injection) → Signal → QML bindings refresh
```

Dependencies point one way: `qml → bridge → core`. `core/` never imports Qt
(which is why it can be verified with pytest without rendering — do not break
this property).

## Hard Rules (planning.md §3.0 — violations get rejected in review)

1. **Python = data/state/logic, QML = view only.** All state is owned by
   `ProcessController` in `bridge/controller.py`. In QML:
   - No holding data in `property var`
   - No computing state or branching in JS functions (e.g. next-step index math)
   - No file/YAML access
   - User input is forwarded only via Python slot calls
   - **Sole exception**: camera yaw/pitch/distance (view-only state →
     `OrbitCameraRig.qml`)
2. **No QtQuick3D built-in primitives (`#Cube`, etc.).** Even decorations like
   the grid and axes are built as vertices in Python and injected via
   `QQuick3DGeometry` (`bridge/decor_geometry.py`).
3. **No external 3D libraries (trimesh, etc.).** Boolean operations and mesh
   generation are implemented entirely by hand.
4. **Coordinate conversion happens only in `core/yaml_loader.py`.** YAML is
   z-up; all internal code is y-up. Never swap axes anywhere else.
5. **Documentation languages**: code comments = Korean (educational material,
   keep the `[교육 노트]` style), README.md = English (interview submission).
   Commit messages follow the Korean convention.

## Working Notes

- The user is a 3D graphics beginner — when modifying `core/`, keep and extend
  the existing `[교육 노트]` comment level of explanation (so a reader can follow
  the vertex → triangle → face → shape progression).
- For planning/design changes, review and update `planning.md`/`design.md`
  before touching code.
- Any `core/` logic change must come with matching pytest additions/updates and
  a passing run. Key property tests: subtraction volume conservation, single box
  = 24 vertices / 36 indices, shared-face cancellation.
- Be careful with winding/normals when touching mesh code:
  `test_triangle_geometric_normal_matches_stored_normal` in
  `tests/test_mesh.py` verifies this geometrically.
- After modifying QML, self-review that no data storage or state computation
  crept in.
- Floating-point comparison uses `EPSILON` in `core/model.py`; plane grouping
  uses the `_PLANE_DECIMALS` rounding in `core/mesh.py` — never compare floats
  with `==` directly.
- In PyInstaller bundles, resources are resolved from `sys._MEIPASS` — never
  hardcode qml/yaml paths; go through `PROJECT_DIR` in `main.py`.
