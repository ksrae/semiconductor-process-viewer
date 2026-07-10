# Semiconductor Process Viewer

A 3D semiconductor fabrication process simulator built with **Python + QML (QtQuick3D)**.
Process steps (deposit / etch) are defined in YAML and replayed step by step in an
interactive 3D view — all geometry is computed in Python and rendered as raw triangle
meshes, without any built-in 3D primitives.

| Full process (9/9) | Trench Etch (3/9) | Metal Fill (4/9) |
|---|---|---|
| ![final](screenshots/app_final.png) | ![trench](screenshots/app_trench_etch.png) | ![fill](screenshots/app_metal_fill.png) |

## Quick Start

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py              # loads process.yaml
.venv/bin/python main.py my_flow.yaml # or any process file
```

Run the tests:

```bash
.venv/bin/python -m pytest tests/
```

## Controls

| Input | Action |
|---|---|
| Click a step in the left panel | Show the result up to that step |
| ⏮ ◀ ▶ ⏭ / `Home` `←` `→` `End` | First / previous / next / last step |
| Left-drag | Orbit camera |
| Scroll wheel | Zoom |
| Right-drag | Pan |
| Double-click | Reset camera |

## Architecture

Strict separation: **Python owns all data and state; QML is a pure view.**
QML holds no data — it binds to controller properties and calls slots.

```
process.yaml
  → core/yaml_loader.py     parse + validate (z-up YAML → y-up scene, converted once here)
  → core/scene_builder.py   apply steps in order (deposit / etch)
  → core/boolean_ops.py     AABB subtraction: box − box → up to 6 disjoint boxes
  → core/mesh.py            faces → cancel internal faces → triangles → binary buffers
  → bridge/geometry.py      QQuick3DGeometry subclass (24-byte stride, uint32 indices)
  → bridge/controller.py    single source of truth: current step, step model, layers
  → qml/                    view only: bindings + slot calls (camera state is the one
                            sanctioned exception — it is pure view state)
```

```
core/      pure Python logic — no Qt Quick dependency, fully unit-tested
bridge/    Python ↔ QML glue (QObject / QAbstractListModel / QQuick3DGeometry)
qml/       Main.qml · StepPanel.qml · Viewport3D.qml · OrbitCameraRig.qml
tests/     pytest suite for boolean ops, mesh generation, YAML loading
```

## How It Works

**Boolean operations.** Every shape is an AABB. Earlier shapes always take priority:

- *Deposit (+)* fills only empty space — the new box is clipped against every existing
  piece and only the remainder is kept.
- *Etch (−)* subtracts the etch box from every existing piece.

Subtracting one box from another slices the remainder along X → Y → Z into at most
6 disjoint boxes, so the whole scene stays a set of non-overlapping AABBs.

**Custom mesh generation.** No `#Cube` / `#Cylinder`. Each visible rectangle becomes
4 vertices (position + normal, 24-byte stride) and 2 triangles (uint32 indices),
packed in Python with `struct` and pushed through a `QQuick3DGeometry` subclass.
Vertices are never shared across faces because normals differ at corners
(one box = 24 vertices, 36 indices). Even the floor grid and axis lines are
Python-generated line primitives.

**Internal face removal.** After boolean ops, same-material pieces sit flush against
each other. Faces are grouped by plane; where two opposing faces overlap, the shared
region is interior and is carved away from both via 2D rectangle subtraction —
handling *partial* overlaps, not just identical face pairs. This is what keeps
semi-transparent materials (the blue oxide) free of internal-wall artifacts.

## YAML Format

Coordinates are **z-up** (z is the stacking direction, as in process cross-sections);
the loader converts to the renderer's y-up world in one place.

```yaml
name: "Semiconductor Process Demo"
steps:
  - name: "Silicon Substrate"
    action: deposit            # deposit | etch
    material: silicon          # required for deposit, ignored for etch
    box: { min: [0, 0, 0], max: [100, 100, 20] }
  - name: "Trench Etch"
    action: etch
    box: { min: [30, 30, 25], max: [70, 70, 35] }
materials:
  silicon: { color: "#8a8f98", opacity: 1.0 }
  oxide:   { color: "#4a90d9", opacity: 0.55 }
```

Validation errors (unknown action, missing material, min ≥ max, undefined material)
are reported in-app with a clear message.

## Packaging (standalone executables)

Native apps must be built **per OS** (no cross-compilation — same as Electron).
The PyInstaller spec trims unused Qt modules (QtWebEngine alone is 200 MB+):

```bash
pip install pyinstaller
pyinstaller --noconfirm SemiconductorProcessViewer.spec
# → dist/SemiconductorProcessViewer.app (macOS) / dist/SemiconductorProcessViewer/ (Windows, Linux)
```

To build for all three OSes at once, push the repo to GitHub and run the
`Build executables` workflow (`.github/workflows/build.yml`) — each OS runner
builds its own binary and uploads it as an artifact.

Note: unsigned binaries trigger OS warnings on other machines
(macOS Gatekeeper: right-click → Open; Windows SmartScreen: "Run anyway").
Proper distribution requires code signing / notarization.

## Notes

- Code comments are written in Korean — the `core/` modules double as teaching
  material for 3D-graphics beginners (vertex → triangle → face → solid).
- `planning.md` contains the original design document (in Korean).
- `STUDY_GUIDE.md` is a semester-course-style tutorial (in Korean) covering everything
  from terminal basics and Python to QML and 3D graphics, using this project as the textbook.
