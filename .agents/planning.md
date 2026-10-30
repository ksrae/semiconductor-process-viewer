# 반도체 공정 시뮬레이터 (Semiconductor Process Viewer) 기획서

Python + QML(QtQuick3D) 기반 3D 반도체 공정 시뮬레이션 뷰어.
YAML로 정의된 공정 스텝(Deposit/Etch)을 순서대로 실행하며, 유저가 좌측 패널에서 스텝을 선택하면 해당 시점까지의 3D 결과를 렌더링한다.

---

## 0. 확정된 결정 사항 (2026-07-03 검토 완료)

| 항목 | 결정 |
|------|------|
| 3D 렌더링 | QtQuick3D 사용 (스펙이 QQuick3DGeometry를 지정). 금지 대상은 내장 프리미티브(#Cube 등)뿐 |
| 외부 3D 라이브러리 | trimesh 등 사용 안 함 — 불리언 연산·메시 생성 전부 직접 구현 |
| 역할 분리 | Python = 데이터·상태·로직 전담, QML = 뷰 전용 (3.0절) |
| 좌표계 | YAML은 z-up(공정 관례), yaml_loader에서 QtQuick3D의 y-up으로 한 번 변환 |
| 카메라 상태 | 뷰 전용 상태이므로 유일한 예외로 QML에서 관리 |
| Python 버전 | 3.14 우선 시도, PySide6 미지원 시 3.13/3.12 venv로 자동 전환 |
| 문서 언어 | 코드 주석 = 한국어(교육자료용), README = 영어(면접 제출용) |
| 샘플 공정 | 참고 이미지의 9스텝 흐름 재현 (Substrate → Oxide → Trench Etch → Metal Fill → …) |

---

## 1. 목표 및 요구사항

### 필수 요구사항 (스펙)
| # | 항목 | 내용 |
|---|------|------|
| 1 | YAML 파싱 | 공정 스텝을 YAML로 정의, Python 데이터 모델(AABB)로 파싱 |
| 2 | 불리언 연산 | Deposit(+): 빈 공간만 채움(기존 도형 우선), Etch(-): 모든 기존 도형에서 제거. 박스-박스 차집합은 최대 6조각 |
| 3 | 커스텀 메시 | QtQuick3D 내장 프리미티브 금지. Python에서 정점(pos+normal, 24바이트 stride) + uint32 인덱스 생성, QQuick3DGeometry 서브클래스로 전달 |
| 4 | 내부 면 제거 | 같은 재질의 인접 조각 사이 공유 면 제거 (평면별 그룹핑 → 마주보는 면 상쇄) |
| 5 | 스텝 리플레이 | 좌측 스텝 리스트, 클릭 시 해당 스텝까지 렌더. ⏮ ◀ ▶ ⏭ 네비게이션 버튼 |
| 6 | 오르빗 카메라 | 좌클릭 드래그 회전, 휠 줌 |

### 추가 개선 목표 (면접 차별화 포인트)
- 반투명 재질 지원 (내부 면 제거가 제대로 됐는지 시각적으로 증명됨)
- 스텝 전환 시 부드러운 페이드/등장 효과
- Deposit/Etch를 아이콘·색상으로 구분한 스텝 리스트 (참고 이미지의 녹색/빨간색 뱃지)
- 카메라 리셋, 우클릭 팬(pan) 등 조작성 보강
- 바닥 그리드 + 축 표시 (참고 이미지와 동일)
- 불리언 연산/면 제거 로직에 대한 단위 테스트 (렌더링 없이 검증 가능 → 면접에서 설계 설명에 유리)
- 교육자료 활용 대비: core/ 로직에 3D 입문자용 주석, README에 개념 설명(정점→삼각형→면→도형)

### 아키텍처 제약 (확정)
- **Python = 데이터·상태·로직 전담, QML = 뷰 전용** (3.0절에 상세 규칙)
- trimesh 등 외부 3D 연산 라이브러리 사용 안 함 — 불리언 연산·메시 생성 전부 직접 구현

---

## 2. 기술 스택

| 구분 | 선택 | 이유 |
|------|------|------|
| GUI | **PySide6** (Qt for Python) | QtQuick3D + QQuick3DGeometry 공식 지원, LGPL |
| 3D | **QtQuick3D** (QML) | 요구사항 명시. View3D + 커스텀 Geometry |
| YAML | **PyYAML** | 표준적 선택, safe_load 사용 |
| 테스트 | **pytest** | 불리언/면제거 로직 단위 테스트 |
| Python | 3.14 (설치됨) | ⚠️ 리스크: PySide6 최신 버전의 3.14 지원 여부 설치 시 확인 필요. 미지원 시 3.12/3.13 가상환경으로 전환 |

---

## 3. 아키텍처

### 3.0 대원칙: Python = 데이터, QML = 뷰 (엄격한 역할 분리)

**QML은 어떤 데이터도 소유·관리하지 않는다.** 모든 상태의 단일 소스(Single Source of Truth)는 Python이다.

| 책임 | Python | QML |
|------|--------|-----|
| 공정 스텝 데이터, 현재 스텝 번호 | ✅ `ProcessController` | ❌ 바인딩만 |
| 불리언 연산, 메시 생성 | ✅ `core/` | ❌ |
| 스텝 리스트 | ✅ `QAbstractListModel` | ❌ 델리게이트로 표시만 |
| 지오메트리(정점/인덱스) | ✅ `QQuick3DGeometry` 서브클래스에 주입 | ❌ 참조만 |
| 재질 색/투명도 | ✅ Python이 프로퍼티로 노출 | ❌ 바인딩만 |
| 버튼 활성화 여부 (`canGoNext` 등) | ✅ Python 프로퍼티 | ❌ 바인딩만 |
| 유저 입력 (클릭, 키보드) | — | 이벤트를 받아 **Python 슬롯 호출만** |
| 카메라 조작 (드래그/줌) | — | ✅ 순수 뷰 인터랙션이므로 QML 담당* |

단방향 데이터 흐름:
```
유저 입력(QML) → Python 슬롯 호출 → Python이 상태 변경·재계산
             → Signal/프로퍼티 통지 → QML이 자동 갱신 (바인딩)
```

금지 사항 (QML 쪽):
- `property var`로 데이터 보관, JS 배열/객체로 스텝 목록 관리
- JS 함수로 상태 계산·분기 (예: 다음 스텝 인덱스 계산)
- QML에서 YAML/파일 접근

\* 카메라(yaw/pitch/거리)는 "무엇을 보여줄까"가 아니라 "어떻게 볼까"에 해당하는 뷰 전용 상태이므로 QML에 두는 것을 기본안으로 함. 원하면 이것도 Python으로 끌어올릴 수 있음(질문 항목 참고).

### 3.1 디렉토리 구조

```
pyqt-sample/
├── main.py                  # 앱 엔트리포인트 (QGuiApplication + QML 로드)
├── process.yaml             # 공정 정의 (샘플 데이터)
├── core/
│   ├── model.py             # AABB, Step, Material 데이터 모델
│   ├── yaml_loader.py       # YAML → List[Step] 파싱 + 검증
│   ├── boolean_ops.py       # AABB 차집합(최대 6조각), deposit/etch 적용
│   ├── scene_builder.py     # 스텝 N까지 누적 실행 → 재질별 조각 리스트
│   └── mesh.py              # 조각들 → 면 수집 → 내부 면 상쇄 → 정점/인덱스 바이너리
├── bridge/
│   ├── geometry.py          # QQuick3DGeometry 서브클래스 (재질별 1개)
│   ├── step_model.py        # QAbstractListModel: 스텝 리스트 (name/action/material/상태 role)
│   └── controller.py        # QObject: 유일한 상태 소유자 — currentStep, 네비게이션 슬롯, 씬 갱신
├── qml/
│   ├── Main.qml             # 레이아웃 (좌측 패널 + View3D)
│   ├── StepPanel.qml        # 스텝 리스트 + 네비게이션 버튼
│   ├── Viewport3D.qml       # View3D, 카메라, 조명, 그리드
│   └── OrbitCameraRig.qml   # 드래그 회전 / 휠 줌 / 팬
└── tests/
    ├── test_boolean_ops.py
    └── test_mesh.py
```

### 데이터 흐름
```
process.yaml
  → yaml_loader (검증·파싱)                      [Python]
  → List[Step]                          # step = (name, action, material, AABB)
  → ProcessController가 보관 (단일 소스)          [Python]
  ── 유저가 스텝 클릭/버튼 → QML이 controller.selectStep(i) 슬롯 호출 ──
  → scene_builder.build(steps[:n])      # 순서대로 deposit/etch 적용   [Python]
  → Dict[material, List[AABB]]          # 재질별 조각 목록
  → mesh.generate(pieces)               # 면 수집 → 내부 면 상쇄 → 삼각형화
  → (vertex_bytes, index_bytes)         # 24B stride, uint32 index
  → ProcessGeometry(QQuick3DGeometry)   # setVertexData / setIndexData [Python]
  → Signal/프로퍼티 변경 통지
  → QML은 바인딩으로 자동 갱신 (Model + PrincipledMaterial)             [QML: 표시만]
```

### 핵심 설계 결정
1. **스텝 결과는 매번 처음부터 재계산** (0..N 누적 실행). 스텝 수가 수십 개 수준이고 AABB 연산은 저렴하므로 캐싱 불필요 → 단순함 우선. (성능 문제 시 스텝별 스냅샷 캐시로 확장 가능)
2. **재질(material)당 Geometry 1개**: 같은 재질 조각을 하나의 메시로 병합해야 내부 면 상쇄가 의미 있음. QML에는 `Repeater3D`로 재질별 Model 생성.
3. **면 상쇄는 사각형(quad) 단위가 아니라 "겹치는 영역" 단위**: 두 quad가 같은 평면에서 부분적으로만 겹칠 수 있음(크기가 다른 조각 인접). → 평면별로 마주보는 면들의 **2D 사각형 차집합**을 구해 겹친 부분만 제거. AABB 차집합과 동일한 로직을 2D로 재사용.
4. **좌표계**: YAML은 (x, y, z) min/max. QtQuick3D는 Y-up 오른손 좌표계 → z를 높이로 쓸 경우 변환 규칙을 yaml_loader 한 곳에서만 처리.
5. **QML은 뷰 전용 (3.0 대원칙)**: 스텝 리스트는 `QAbstractListModel`, 현재 스텝·버튼 활성화 등 모든 상태는 `ProcessController`의 프로퍼티. QML은 바인딩과 슬롯 호출만 한다. 카메라 조작만 뷰 전용 상태로 QML에 허용.

---

## 4. 핵심 알고리즘

### 4.1 AABB 차집합 (`subtract(a, b) → List[AABB]`, 최대 6조각)
`b`(빼는 박스)와 `a`의 교집합이 없으면 `[a]` 반환. 교집합이 있으면 축별로 슬라이스:
```
1. X축: a에서 교집합 왼쪽/오른쪽 → 최대 2조각, 남은 가운데 슬랩으로 진행
2. Y축: 가운데 슬랩에서 교집합 아래/위 → 최대 2조각
3. Z축: 남은 부분에서 앞/뒤 → 최대 2조각
```
퇴화(두께 0) 조각은 버림. **성질: 결과 조각들은 서로 겹치지 않고, 합집합 = a − b.**

### 4.2 Deposit / Etch
```python
def deposit(existing: list[Piece], new_box: AABB, material) -> list[Piece]:
    # 새 박스에서 기존 '모든' 조각을 순서대로 빼고 남은 부분만 추가
    remains = [new_box]
    for p in existing:
        remains = [r2 for r in remains for r2 in subtract(r, p.box)]
    return existing + [Piece(box, material) for box in remains]

def etch(existing: list[Piece], etch_box: AABB) -> list[Piece]:
    # 모든 기존 조각에서 etch 박스를 뺌
    return [Piece(r, p.material) for p in existing for r in subtract(p.box, etch_box)]
```

### 4.3 메시 생성 + 내부 면 제거
1. 재질별로 조각들을 모아 각 AABB의 6면(quad)을 수집. 각 면의 키 = `(축, 평면좌표, 법선방향)`
2. 같은 평면(축+좌표)에서 **법선이 반대인 면들끼리** 2D 겹침 영역을 상호 차감
   - 예: +X 면과 −X 면이 x=5 평면에서 겹치면 겹친 사각형만큼 양쪽 모두 제거
   - 2D 사각형 차집합(최대 4조각)으로 구현 — 4.1의 2D 버전
3. 남은 quad들을 삼각형 2개씩으로 변환. 정점은 면마다 독립(법선이 다르므로 공유 금지)
   - **와인딩 순서 주의**: 법선 방향과 CCW 일치시켜 back-face culling에서 안 보이는 면이 생기지 않도록
4. `struct.pack` 또는 numpy로 바이너리 직렬화 → `QByteArray`

### 4.4 YAML 스키마 (안)
```yaml
name: "Semiconductor Process Demo"
steps:
  - name: "Silicon Substrate"
    action: deposit            # deposit | etch
    material: silicon          # etch는 material 불필요
    box: { min: [0, 0, 0], max: [100, 100, 20] }
  - name: "Oxide Growth"
    action: deposit
    material: oxide
    box: { min: [0, 0, 20], max: [100, 100, 35] }
  - name: "Trench Etch"
    action: etch
    box: { min: [40, 40, 25], max: [60, 60, 35] }
materials:
  silicon: { color: "#8a8f98", opacity: 1.0 }
  oxide:   { color: "#4a90d9", opacity: 0.55 }
  metal:   { color: "#e8b93e", opacity: 1.0 }
```

### 4.5 UI 구성 (참고 이미지 기준)
- **좌측 패널 (다크 톤)**: "Process Steps" 헤더 + `Step N / M` 표시. 각 항목: 액션 뱃지(Deposit=녹색, Etch=빨강) + 스텝명 + 재질명. 현재 스텝 하이라이트, 완료된 스텝 체크 표시
- **하단 네비게이션**: ⏮(처음) ◀(이전) ▶(다음) ⏭(마지막) — 키보드 ←/→ 도 지원
- **3D 뷰**: 어두운 배경, 바닥 그리드, 원점 축 헬퍼, DirectionalLight + 약한 ambient
- **카메라**: 타깃(씬 중심) 기준 오르빗. 좌드래그=회전(yaw/pitch, pitch 클램프), 휠=줌(거리 클램프), 우드래그=팬(선택)

---

## 5. 개발 단계 및 마일스톤

| 단계 | 내용 | 완료 기준 |
|------|------|-----------|
| M0 | 환경 구성: venv, PySide6/PyYAML/pytest 설치, 빈 QML 창 실행 | 창이 뜬다 (PySide6-Python3.14 호환 확인 포함) |
| M1 | 코어 로직: model, boolean_ops, scene_builder + 단위 테스트 | pytest 통과 (차집합 6조각, deposit 우선순위, etch 케이스) |
| M2 | 메시 생성: mesh.py (면 수집·상쇄·삼각형화) + 단위 테스트 | 단일 박스=24정점/36인덱스, 인접 박스 내부 면 소멸 검증 |
| M3 | 렌더링 브리지: QQuick3DGeometry 서브클래스, 박스 하나 화면 표시 | 커스텀 지오메트리 박스가 정상 렌더 (법선/와인딩 OK) |
| M4 | 오르빗 카메라: 회전/줌/팬 | 마우스 조작 자연스러움 |
| M5 | 스텝 UI: QAbstractListModel + ProcessController, 좌측 패널, 네비게이션 | YAML 스텝 클릭 → 3D 갱신 동작. QML에 데이터/상태 코드 없음 검수 |
| M6 | 폴리시: 샘플 YAML(참고 이미지 수준 8~9스텝), 재질 색/투명도, 그리드/축, 스타일링 | 참고 이미지와 동등 이상 |
| M7 | 마무리: README, 스크린샷, 에러 처리(YAML 검증 메시지) | 클론 → 실행까지 문서만으로 가능 |

**의존 관계**: M1 → M2 → M3 이 핵심 경로. M4(카메라)와 M5(UI)는 M3 이후 병렬 가능.

---

## 6. AI 프롬프트 계획

각 마일스톤을 AI에게 지시할 때 사용할 프롬프트. **한 번에 전부 시키지 않고 단계별로 나눠 검증하며 진행**하는 것이 핵심 전략.

### P0 — 환경 구성
> pyqt-sample 프로젝트에 Python 가상환경을 만들고 PySide6, PyYAML, pytest를 설치해줘. Python 3.14에서 PySide6가 동작하는지 확인하고, 안 되면 3.13/3.12로 venv를 만들어. 설치 후 QtQuick3D로 빈 다크 배경 창을 띄우는 최소 main.py + Main.qml을 만들어 실행이 되는지 확인해줘.

### P1 — 코어 데이터 모델과 불리언 연산
> core/model.py에 AABB(min/max 3D 좌표), Piece(box+material), Step(name, action, material, box) 데이터클래스를 만들어줘. core/boolean_ops.py에 subtract(a, b)를 구현해: 두 AABB의 차집합을 X→Y→Z 축 순서로 슬라이스해 최대 6개의 겹치지 않는 AABB로 반환하고, 두께 0인 퇴화 조각은 버려. 이어서 deposit(기존 조각 우선, 새 박스에서 기존 전부를 뺀 나머지만 추가)과 etch(모든 기존 조각에서 etch 박스 차감)를 구현해. tests/test_boolean_ops.py에 교집합 없음/완전 포함/부분 겹침/모서리 관통 케이스와 "차집합 조각들의 부피 합 = 원본 − 교집합" 성질 테스트를 작성하고 pytest로 통과시켜줘.

### P2 — YAML 파서와 씬 빌더
> core/yaml_loader.py를 만들어 process.yaml을 List[Step]과 재질 딕셔너리로 파싱해줘. 스키마는 planning.md 4.4 참고. min > max, 알 수 없는 action, deposit인데 material 누락 같은 오류는 명확한 메시지로 raise해. core/scene_builder.py의 build(steps, n)은 앞에서부터 n개 스텝을 순서대로 적용해 재질별 조각 리스트를 반환해. 참고 이미지 수준의 8~9 스텝 샘플 process.yaml(기판→산화막→트렌치 식각→금속 채움→…)도 작성해줘.

### P3 — 메시 생성과 내부 면 제거
> core/mesh.py를 구현해줘. 입력은 같은 재질의 AABB 조각 리스트. (1) 각 박스의 6면을 (축, 평면좌표, 법선부호) 키로 수집, (2) 같은 평면에서 법선이 반대인 면끼리 2D 사각형 차집합으로 겹친 영역을 양쪽에서 제거, (3) 남은 사각형을 삼각형 2개로 분할해 정점(pos 3f + normal 3f, stride 24바이트)과 uint32 인덱스 바이너리(bytes)로 직렬화해. 법선 방향과 CCW 와인딩을 일치시켜. 정점은 면 간 공유 금지. 테스트: 단일 박스는 24정점/36인덱스, 같은 크기 두 박스가 면을 맞대면 내부 두 면이 사라져 총 면적이 감소, 부분 겹침(크기 다른 박스 인접)이면 겹친 부분만 제거되는지 검증해줘.

### P4 — QQuick3DGeometry 브리지와 첫 렌더
> bridge/geometry.py에 QQuick3DGeometry 서브클래스 ProcessGeometry를 만들어줘. QML에서 인스턴스화할 수 있게 QML_ELEMENT로 등록하고, mesh.py의 (vertex_bytes, index_bytes)를 setVertexData/setIndexData로 주입, PositionSemantic·NormalSemantic·IndexSemantic 어트리뷰트와 stride 24, bounds를 설정해. Main.qml의 View3D에 DirectionalLight + 카메라를 두고 박스 하나를 PrincipledMaterial로 렌더해 법선과 와인딩이 올바른지(모든 면이 보이고 음영이 자연스러운지) 확인해줘.

### P5 — 오르빗 카메라
> qml/OrbitCameraRig.qml을 만들어줘. 씬 중심을 타깃으로: 좌클릭 드래그로 yaw/pitch 회전(pitch는 ±85°로 클램프), 휠로 거리 줌(최소/최대 클램프, 지수적 감쇠), 우클릭 드래그로 팬. Node 계층(yaw Node > pitch Node > z 오프셋 카메라) 구조로 구현하고 내장 컨트롤러(OrbitCameraController)는 쓰지 말아줘. 카메라 리셋 함수도 노출해줘. 카메라는 뷰 전용 상태이므로 QML 내부에서만 관리하고, 그 외 어떤 데이터도 QML에 두지 마.

### P6 — 스텝 패널과 리플레이
> "Python이 모든 상태를 소유하고 QML은 뷰만 담당한다"는 원칙(planning.md 3.0)을 엄격히 지켜서 구현해줘. bridge/step_model.py에 QAbstractListModel 기반 StepListModel(role: name, action, material, done/current 상태), bridge/controller.py에 ProcessController를 만들어: currentStep/stepCount/canGoPrev/canGoNext 프로퍼티(Notify signal 포함), goFirst/goPrev/goNext/goLast/selectStep(i) 슬롯. 스텝 변경 시 Python에서 scene_builder+mesh를 실행해 재질별 지오메트리를 갱신하고 Signal로 QML에 통지해. qml/StepPanel.qml은 참고 이미지처럼: 다크 패널, "Process Steps" 헤더, Step N/M, 각 항목에 Deposit=녹색/Etch=빨강 뱃지와 재질명, 현재 스텝 하이라이트, 지나온 스텝 체크마크, 하단에 ⏮◀▶⏭ 버튼(활성화 여부는 canGoPrev/canGoNext 바인딩). 키보드 ←/→는 슬롯 호출로만 연결하고, QML에 property var 데이터 보관이나 JS 상태 계산이 없는지 마지막에 스스로 검수해줘.

### P7 — 폴리시와 문서화
> 마무리해줘: (1) 바닥 그리드와 원점 축 헬퍼(이것도 커스텀 지오메트리 라인으로), (2) 재질 투명도 렌더링 확인(oxide 반투명 — 내부 면 제거 효과가 보여야 함), (3) YAML 오류 시 유저에게 보이는 에러 다이얼로그, (4) README.md에 실행 방법·아키텍처 요약·스크린샷, (5) 전체 pytest 통과 확인, (6) QML 전 파일 검수 — 데이터 보관·상태 계산 코드가 남아있지 않은지(3.0 원칙), (7) core/ 로직에 교육용 주석 보강(3D 입문자가 정점→삼각형→면→도형 흐름을 따라갈 수 있게).

---

## 7. 리스크와 대응

| 리스크 | 가능성 | 대응 |
|--------|--------|------|
| PySide6가 Python 3.14 미지원 | 중 | M0에서 즉시 확인, 실패 시 3.13/3.12 venv로 전환 (코드 영향 없음) |
| QQuick3DGeometry Python 바인딩 세부 차이 (setStride, addAttribute 시그니처) | 중 | M3에서 최소 박스 1개로 먼저 검증 후 진행 |
| 반투명 재질의 렌더 순서 문제 (알파 블렌딩 아티팩트) | 중 | 불투명 먼저·반투명 나중 렌더, 필요 시 depthDrawMode 조정. 내부 면 제거가 핵심 완화책 |
| 부분 겹침 면 상쇄의 엣지 케이스 (부동소수점 좌표 비교) | 중 | 평면 좌표를 반올림 키(epsilon)로 그룹핑, 테스트로 커버 |
| 스텝 많아질 때 재계산 비용 | 저 | 현 스케일(수십 스텝×수십 조각)에선 무시 가능. 필요 시 스텝별 캐시 |

---

## 8. 검증 계획

- **로직**: pytest — 불리언 연산 성질 테스트(부피 보존), 메시 정점/인덱스 수, 면 상쇄 면적 검증
- **렌더링**: 각 마일스톤마다 실행해 육안 확인 (법선 오류는 음영·컬링으로 즉시 드러남)
- **시나리오**: 참고 이미지의 공정 순서(기판 → 산화 → 트렌치 식각 → 금속 채움 → 식각 → via → 상부 배선)를 process.yaml로 재현, 각 스텝 클릭하며 결과 비교
- **최종**: 클린 클론 → README만 보고 실행 가능한지 확인
