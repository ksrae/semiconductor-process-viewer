# skills.md — Recipes for Recurring Tasks

Step-by-step procedures for common work on this project. Architecture background
is in [design.md](design.md); hard rules are in [claude.md](claude.md).

---

## 1. Set up and run

```bash
cd /Users/sungraekim/workspaces/python/pyqt-sample
python3 -m venv .venv && source .venv/bin/activate   # first time only
pip install -r requirements.txt                      # PySide6, PyYAML, pytest
python main.py                                       # opens the viewer window
python main.py my-process.yaml                       # custom process file
```

- Quit with Ctrl+C in the terminal (handled cleanly via a SIGINT waker timer)
  or by closing the window.
- If the window opens but shows an error screen, the message is a
  `ProcessFileError` from `core/yaml_loader.py` — fix the YAML it points at.

## 2. Run tests

```bash
python -m pytest tests/            # all tests (no GUI/display required)
python -m pytest tests/test_mesh.py -k winding -v   # narrow to one area
```

Tests cover only `core/` (pure Python). Rendering correctness is verified
visually — see recipe 8.

## 3. Add or modify a process step (YAML only, no code)

1. Edit `process.yaml`. Remember: coordinates are **z-up** and z is height.
   Common patterns (also documented at the top of the file):
   - Stack on top: new layer's `min.z` = lower layer's `max.z`
   - Fill a hole: deposit with the **same box** as a previous etch
     (deposit only fills empty space, so exactly the hole gets filled)
   - Centered feature: min/max symmetric around 50 (stage is 0–100)
2. If the step is a `deposit`, its `material` must exist under `materials:`
   — otherwise loading fails with a clear error.
3. Run `python main.py` and click through the steps to verify.

## 4. Add a new material

1. Add it under `materials:` in `process.yaml`:
   `mymat: { color: "#aabbcc", opacity: 0.7 }`
2. Nothing else — `ProcessController` builds one `MaterialLayer` (and one
   geometry) per material automatically, and `Viewport3D.qml`'s `Repeater3D`
   instantiates a Model for it.
3. `opacity < 1.0` automatically switches the material to alpha blending.
   Translucent materials are the visual proof that interior-face removal works
   — if you see internal walls through a translucent layer, mesh logic broke.

## 5. Change core logic (boolean ops / mesh)

1. Read the `[교육 노트]` comments in the target module first; they explain the
   invariants the code relies on.
2. Make the change **without importing Qt into `core/`**.
3. Update or add tests in `tests/` in the same commit. Invariants that must
   keep passing:
   - `subtract`: pieces don't overlap; total volume = original − intersection
   - single box mesh: 24 vertices / 36 indices
   - adjacent same-material boxes: shared faces cancel (area decreases)
   - stored normals match geometric (cross-product) normals — winding
4. `python -m pytest tests/` must pass, then verify visually (recipe 8).

## 6. Expose new state to QML

Follow the one-way pattern (see `bridge/controller.py` for reference):

1. Store the value privately on `ProcessController` (`self._foo`).
2. Expose it as `@Property(..., notify=someSignal)` — or `constant=True` if it
   never changes after construction.
3. Mutate it only inside Python; emit the notify signal after mutation.
4. In QML, **bind only** (`text: controller.foo`). If the user can change it,
   add a `@Slot` and call it from QML — never compute the new value in JS.

## 7. Add a new custom geometry (decoration etc.)

Built-in primitives are forbidden; follow `bridge/decor_geometry.py`:

1. Subclass `QQuick3DGeometry` (or `_LineGeometryBase` for lines) and decorate
   with `@QmlElement` (module `ProcessViewer`, major version 1).
2. Pack vertices with `struct.pack` — triangles: pos+normal, stride 24;
   lines: pos only, stride 12, `PrimitiveType.Lines`.
3. Always `clear()` → set stride/primitive/attributes → `setVertexData` →
   `setBounds` → `update()`.
4. Import the module in `main.py` so registration happens (see the
   `decor_geometry` noqa import).
5. Use it from QML: `import ProcessViewer` then `geometry: MyGeometry { ... }`.

## 8. Verify rendering visually

Logic bugs are caught by pytest, but normals/winding/blending need eyes:

1. `python main.py`, then orbit (left-drag), zoom (wheel), pan (right-drag),
   reset (double-click).
2. Checklist:
   - No missing/invisible faces while orbiting (winding + back-face culling OK)
   - Shading changes smoothly per face (normals OK)
   - Translucent oxide shows no internal walls (interior-face removal OK)
   - Step through ⏮◀▶⏭ and keyboard ←/→/Home/End — scene matches each step
3. Compare against `screenshots/` for the expected final look.

## 9. Build standalone executables

Local (current OS only — native apps cannot be cross-compiled):

```bash
pip install pyinstaller
pyinstaller --noconfirm SemiconductorProcessViewer.spec
# → dist/SemiconductorProcessViewer.app (macOS) / dist/SemiconductorProcessViewer/ (Win, Linux)
```

All three OSes via CI: push a `v*` tag, or GitHub → Actions →
"Build executables" → Run workflow. Artifacts appear per OS after the run.
The workflow runs pytest before building — a failing test fails the build.

Bundle path rule: resources (qml/, process.yaml) are found through
`PROJECT_DIR` in `main.py`, which resolves to `sys._MEIPASS` when frozen.
New resource files must also be added to the datas list in
`SemiconductorProcessViewer.spec`.

## 10. Update documentation after a change

| What changed | Update |
|--------------|--------|
| Architecture, algorithm, module responsibility | [design.md](design.md) |
| Requirements, scope, milestones | [../planning.md](../planning.md) |
| How to run / user-facing behavior | [../README.md](../README.md) (English) |
| Educational content, new concepts in core/ | [../STUDY_GUIDE.md](../STUDY_GUIDE.md) + `[교육 노트]` comments (Korean) |
| Recurring procedures | this file |
