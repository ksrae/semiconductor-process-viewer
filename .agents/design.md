# Design Document (design.md)

> This document describes the design **as actually implemented in the current code**.
> For requirements, milestones, and risks from the planning phase, see
> [../planning.md](../planning.md) (which serves as plan.md).

Semiconductor Process Simulator — a 3D process viewer built on PySide6 + QtQuick3D.
It applies Deposit/Etch steps defined in YAML in order and renders the result up to
the selected step using custom geometry.

---

## 1. Core Principle: Python = data/state/logic, QML = view only

Python is the single source of truth for all state.

| Responsibility | Owner |
|----------------|-------|
| Process step data, current step number, button enablement | Python (`ProcessController`) |
| Boolean operations, mesh generation | Python (`core/`) |
| Step list | Python (`StepListModel`, QAbstractListModel) |
| Geometry (vertex/index binary) | Python (`ProcessGeometry`) |
| Material color/opacity | Python (`MaterialLayer` properties) |
| User input | QML receives it and **only calls Python slots** |
| Camera state (yaw/pitch/distance) | **The sole exception** — view-only state, owned by QML (`OrbitCameraRig`) |

Unidirectional data flow:

```
User input (QML) → Python slot call → Python mutates state and recomputes
               → Signal/property notification → QML updates automatically via bindings
```

Forbidden on the QML side: holding data in `property var`, computing state or
branching in JS, accessing files/YAML from QML, using built-in primitives
(`#Cube`, etc.).

## 2. Directory Structure and Module Responsibilities

```
pyqt-sample/
├── main.py                  # Entry point: load YAML → create controller → load QML
├── process.yaml             # Sample process (9 steps: substrate→oxide→trench→metal→CMP→cap→via→top line)
├── core/                    # Pure Python logic (no Qt dependency → testable with pytest alone)
│   ├── model.py             # AABB, Piece, Step, Action, EPSILON — data model
│   ├── yaml_loader.py       # YAML → ProcessDefinition parsing/validation, z-up→y-up conversion
│   ├── boolean_ops.py       # subtract (max 6 pieces), deposit, etch
│   ├── scene_builder.py     # build_scene(steps, n): cumulative step application, group_by_material
│   └── mesh.py              # face collection → interior-face removal → triangulation → binary (MeshData)
├── bridge/                  # Python ↔ QML boundary (depends on Qt)
│   ├── controller.py        # ProcessController: sole state owner + MaterialLayer
│   ├── step_model.py        # StepListModel(QAbstractListModel): name/action/material/done/isCurrent roles
│   ├── geometry.py          # ProcessGeometry(QQuick3DGeometry): injects mesh binaries
│   └── decor_geometry.py    # GridGeometry, AxisLineGeometry: line-primitive decorations
├── qml/                     # View only
│   ├── Main.qml             # Layout, error-screen branching, keyboard shortcuts → slot calls
│   ├── StepPanel.qml        # Step list + ⏮◀▶⏭ navigation (display and slot calls only)
│   ├── Viewport3D.qml       # View3D, lights, Repeater3D (per-material Model), grid/axes, mouse input
│   └── OrbitCameraRig.qml   # Orbit camera (orbit/zoom/pan/reset)
├── tests/                   # Unit tests for core/ logic (no rendering required)
├── SemiconductorProcessViewer.spec  # PyInstaller build spec
└── .github/workflows/build.yml     # 3-OS matrix build CI
```

Dependency direction: `qml → bridge → core` (no reverse references). `core/` knows
nothing about Qt.

## 3. Data Flow (as implemented)

```
process.yaml
  → yaml_loader.load_process()          # validation + z-up→y-up conversion
  → ProcessDefinition(name, steps, materials)
  → ProcessController(process)          # injected into rootContext as "controller" in main.py
  ── user clicks a step / button / key → QML calls selectStep(i)/goNext() etc. ──
  → _set_current(n) → _rebuild_scene()
     → build_scene(steps, n)            # re-apply steps 0..n from an empty scene
     → group_by_material(pieces)        # AABB lists per material
     → _shift_to_center(box)            # translate in xz so the structure is centered at the origin
     → build_mesh(boxes)                # interior-face removal + triangulation → MeshData
     → layer.geometry.set_mesh(mesh)    # inject binaries into QQuick3DGeometry + update()
  → currentStepChanged signal → QML bindings refresh automatically
```

On load failure: the `ProcessFileError` message is passed as the `loadError`
context property and the Loader in `Main.qml` shows an error screen
(controller is None).

## 4. Core Algorithms

### 4.1 AABB subtraction — `boolean_ops.subtract(a, b)` → max 6 pieces

If there is no intersection, return `[a]`. Otherwise slice off the slabs outside
the intersection in X→Y→Z axis order, narrowing the remaining region into the
intersection interval after each axis. Degenerate pieces with thickness ≤
EPSILON (1e-9) are discarded.

**Property**: the resulting pieces never overlap and their union = a − b
(verified by a volume-conservation test).

### 4.2 Deposit / Etch — `boolean_ops.deposit / etch`

- **deposit**: earlier shapes always win. Subtract every existing piece from the
  new box in order and add only what remains as new-material Pieces (early exit
  if fully occluded).
- **etch**: subtract the etch box from every existing piece, regardless of material.

### 4.3 Scene building — `scene_builder.build_scene(steps, count)`

"The result up to step N" is always recomputed from an empty scene. At the scale
of tens of steps × tens of pieces, AABB operations take microseconds, so no
caching is needed — simplicity wins.

### 4.4 Mesh generation + interior-face removal — `mesh.build_mesh(boxes)`

1. Collect the 6 faces of each piece as `Face(axis, plane, sign, rect)`.
   The plane grouping key is `(axis, round(plane, 6))` — absorbs floating-point error.
2. On the same plane, faces with **opposite normals** carve out their overlapping
   regions from each other via 2D rectangle subtraction (`subtract_rect`, max
   4 pieces). Partial overlaps (adjacent pieces of different sizes) remove only
   the shared region.
3. Remaining quads → 2 triangles (0-1-2, 0-2-3). Vertices are never shared
   between faces (normals differ).
4. **Winding**: corners are listed CCW in the (u,v) plane, but if
   `sign * _CROSS_FACTOR[axis] < 0` the order is reversed so the winding matches
   the actual normal direction (for back-face culling).
5. Serialized with `struct.pack("<6f", ...)` →
   `MeshData(vertex_data, index_data, counts, bounds)`.
   Vertex layout: pos 3×float32 + normal 3×float32 = **stride 24 bytes**,
   uint32 indices.

### 4.5 Coordinate conversion — only in yaml_loader

- YAML: **z-up** (process convention — z is the stacking direction)
- QtQuick3D: **y-up** right-handed coordinate system
- `_parse_box` swaps components `(x, y, z) → (x, z, y)`. All downstream code
  only ever sees the y-up world.

## 5. Rendering Bridge

- **One Geometry per material** (`MaterialLayer`): pieces of the same material
  must be merged into one mesh for interior-face cancellation to be meaningful.
  QML creates a `Model` + `PrincipledMaterial` (baseColor/opacity bindings) per
  material via `Repeater3D { model: controller.layers }`.
- `ProcessGeometry` is registered with `@QmlElement` in the `ProcessViewer`
  module (major version 1). Each `set_mesh()` call: `clear()` → reconfigure
  attributes → setVertexData/setIndexData/setBounds → `update()`.
- QQuick3DGeometry can only be parented to a QQuick3DObject, so it is created
  without a parent and pinned with
  `QQmlEngine.setObjectOwnership(CppOwnership)` so the JS GC cannot delete it.
- Translucent materials: `alphaMode: Blend` when `opacity < 1.0`, otherwise
  Opaque. Back-face culling enabled. Interior-face removal is the key mitigation
  for alpha-blending artifacts.
- The grid and axes also obey the no-built-in-primitives rule — Python-generated
  line geometry (`GridGeometry`, `AxisLineGeometry`, PrimitiveType.Lines,
  stride 12 — no normals needed).

## 6. Camera (the sole exception for view-only state)

`OrbitCameraRig.qml` — node hierarchy
`rig (position + yaw) > pitchNode (pitch) > camera (retreats by distance on z)`:

- Left-drag orbit: pitch clamped to ±85°
- Wheel zoom: exponential decay (`0.9985^delta`), distance clamped to 30–1500
- Right-drag pan: moves the target along camera-space right/up vectors
- Double-click reset: restores initial values saved in `Component.onCompleted`
- The initial framing is computed by Python and exposed as properties:
  `sceneCenter`, `sceneRadius` (derived from the bounds with all steps applied;
  distance = radius × 4.2)

The built-in `OrbitCameraController` is not used.

## 7. UI Layout

- **Left StepPanel (dark theme, 280px)**: "Process Steps" header, `Step N / M`,
  each row has an action badge (Deposit = green `+`, Etch = red `−`), step name,
  material name, current-step highlight (blue border), completed-step checkmark (✓).
  Bottom ⏮◀▶⏭ buttons — enablement bound to `canGoPrev`/`canGoNext`.
- **Keyboard**: ←/→/Home/End → `goPrev/goNext/goFirst/goLast` slot calls only.
- **3D view**: dark background (#0a0e1a), MSAA High, 2 DirectionalLights
  (key + fill), floor grid + origin axes (x = red, y = green, z = blue),
  controls hint text at bottom right.
- The macOS native style does not support button customization, so
  `QQuickStyle "Basic"` is forced.

## 8. YAML Schema

```yaml
name: "Process name"            # optional, defaults to the file stem
steps:                          # required, must be non-empty
  - name: "Step name"           # required
    action: deposit | etch      # required
    material: material-name     # required for deposit, unused for etch
    box: { min: [x,y,z], max: [x,y,z] }   # z-up, min < max on all three axes
materials:                      # every material referenced by a deposit must be defined
  material-name: { color: "#rrggbb", opacity: 0.0~1.0 }
```

All validation errors raise `ProcessFileError` and the message is shown verbatim
on the error screen: file not found / YAML syntax error / min ≥ max / unknown
action / deposit missing material / undefined material reference.

## 9. Verification Strategy

- **Logic (pytest, no rendering needed)**: `tests/`
  - `test_boolean_ops.py`: no intersection, full containment, 6-piece split,
    corner overlap, through-hole, volume-conservation property, deposit
    priority, etch cases
  - `test_mesh.py`: single box = 24 vertices / 36 indices, shared face of
    adjacent boxes cancels, partial overlap removes only the shared region,
    geometric normal matches stored normal (winding check), empty input
  - `test_yaml_loader.py`: sample load, z-up→y-up conversion, error messages,
    full scene build
- **Rendering**: run and inspect visually — normal/winding bugs show up
  immediately as shading/culling artifacts. The translucent oxide visually
  proves interior-face removal. See `screenshots/`.

## 10. Packaging & Distribution

- **PyInstaller**: `SemiconductorProcessViewer.spec`. Bundles qml/ and
  process.yaml; `_resource_dir()` in `main.py` resolves resources from
  `sys._MEIPASS` when running frozen.
- **CI** (`.github/workflows/build.yml`): on workflow_dispatch or a `v*` tag
  push, matrix-builds Windows/macOS/Linux. Order: pytest → PyInstaller →
  artifact upload. Linux installs Qt system libraries (libegl1 etc.); macOS
  removes the duplicate COLLECT folder.

## 11. Documentation Map

| Document | Audience | Language |
|----------|----------|----------|
| [../planning.md](../planning.md) | Planning doc (requirements, milestones, prompt plan) — serves as plan.md | Korean |
| [../README.md](../README.md) | Run/architecture guide for interview submission | English |
| [../STUDY_GUIDE.md](../STUDY_GUIDE.md) | Python/QML/3D tutorial for JS developers | Korean |
| Code comments | Include [교육 노트] (study notes) for 3D beginners | Korean |
