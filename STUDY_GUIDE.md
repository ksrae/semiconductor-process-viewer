# 반도체 공정 시뮬레이터로 배우는 Python · QML · 3D 그래픽스

> **한 학기 완성 학습 가이드** — 터미널 명령어부터 3D 렌더링까지, 이 프로젝트의 모든 것을 이해하기 위한 문서.
>
> 대상 독자: 웹 프론트엔드 개발자. JavaScript는 안다고 가정하고, 그 외의 모든 것(Python, 터미널, Qt, QML, 3D)은 처음부터 설명한다. 프론트엔드 지식(npm, React, WebGL 등)에 빗댄 비유가 계속 나오니 그 감각을 살려서 읽으면 훨씬 빠르다.

---

## 목차

- [0장. 준비운동 — 터미널](#0장-준비운동--터미널)
- [1장. Python 시작하기 — 설치부터 실행까지](#1장-python-시작하기--설치부터-실행까지)
- [2장. Python 문법 — JS 개발자를 위한 속성 과정](#2장-python-문법--js-개발자를-위한-속성-과정)
- [3장. Qt와 QML — 데스크톱의 프론트엔드](#3장-qt와-qml--데스크톱의-프론트엔드)
- [4장. Python과 QML의 연결 — 이 프로젝트의 아키텍처](#4장-python과-qml의-연결--이-프로젝트의-아키텍처)
- [5장. 3D 그래픽스 첫걸음](#5장-3d-그래픽스-첫걸음)
- [6장. 핵심 알고리즘 — 불리언 연산과 내부 면 제거](#6장-핵심-알고리즘--불리언-연산과-내부-면-제거)
- [7장. 코드 전체 투어 — 클릭 한 번의 여정](#7장-코드-전체-투어--클릭-한-번의-여정)
- [8장. 직접 해보기 — 연습문제](#8장-직접-해보기--연습문제)
- [9장. 용어집](#9장-용어집)

---

# 0장. 준비운동 — 터미널

## 0.1 터미널이란

**터미널(terminal)**은 글자로 컴퓨터에게 명령을 내리는 창이다. macOS에서는 기본 앱 "터미널(Terminal)"이 있다 (Spotlight에서 `terminal` 검색). 브라우저 개발자 도구의 콘솔과 비슷하게 생겼지만, JavaScript가 아니라 **셸(shell)** 이라는 언어로 명령을 친다. macOS의 기본 셸은 **zsh**다.

터미널을 열면 이런 게 보인다:

```
sungraekim@Adamui-MacBookAir ~ %
```

이걸 **프롬프트(prompt)**라고 한다. "명령을 입력하세요"라는 뜻이다. `사용자이름@컴퓨터이름 현재위치 %` 형식이다. `~`는 홈 폴더(`/Users/sungraekim`)라는 뜻.

## 0.2 꼭 알아야 할 명령어 5개

| 명령어 | 뜻 | 예시 |
|---|---|---|
| `pwd` | **p**rint **w**orking **d**irectory — 내가 지금 어느 폴더에 있나 | `pwd` → `/Users/sungraekim` |
| `ls` | **l**i**s**t — 현재 폴더의 파일 목록 | `ls` (숨김 파일까지: `ls -a`) |
| `cd 경로` | **c**hange **d**irectory — 폴더 이동 | `cd workspaces/python/pyqt-sample` |
| `cd ..` | 한 단계 위 폴더로 | |
| `mkdir 이름` | **m**a**k**e **dir**ectory — 폴더 만들기 | `mkdir test` |

핵심 개념: **터미널에는 항상 "현재 위치"가 있다.** 파일 탐색기(Finder)에서 폴더를 열어놓은 것과 같다. `python main.py` 같은 명령은 "현재 위치"를 기준으로 파일을 찾기 때문에, 명령이 안 될 때 절반은 "엉뚱한 폴더에 있어서"다. 헷갈리면 `pwd`부터 쳐보자.

경로 표기:
- `/Users/sungraekim/...` 처럼 `/`로 시작하면 **절대 경로** (루트부터 전체 주소)
- `qml/Main.qml` 처럼 시작하면 **상대 경로** (현재 위치 기준)
- `~`는 홈 폴더의 줄임말

팁: `cd wor` 까지 치고 **Tab 키**를 누르면 자동완성된다. ↑ 키는 이전 명령 재사용.

## 0.3 프로그램 실행과 종료

터미널에서 `python main.py`처럼 치면 프로그램이 **그 터미널 안에서** 실행된다. 프로그램이 끝날 때까지 터미널은 다음 명령을 받지 않고 기다린다 (멈춘 게 아니다!). 종료하려면:

- 프로그램 창을 닫거나
- 터미널에서 **Ctrl+C** (프로그램에게 "중단해"라는 시그널을 보냄)

---

# 1장. Python 시작하기 — 설치부터 실행까지

## 1.1 Python이란

**Python**은 JavaScript처럼 인터프리터가 소스 코드를 바로 실행하는 언어다. JS와의 위치 비교:

| | JavaScript | Python |
|---|---|---|
| 실행기 | Node.js / 브라우저 | python 인터프리터 |
| 패키지 매니저 | npm / yarn / pnpm | **pip** |
| 의존성 목록 | package.json | **requirements.txt** |
| 의존성 설치 위치 | node_modules | **가상환경(venv)** |
| 실행 | `node app.js` | `python main.py` |
| REPL | `node` 치면 나오는 대화창 | `python` 치면 나오는 대화창 |

주 용도가 다르다: JS는 웹이 본진이고, Python은 데이터 처리·과학 계산·AI·자동화·(이 프로젝트처럼) 데스크톱 앱까지 범용으로 쓰인다.

## 1.2 설치 확인

macOS에는 보통 Python이 이미 있다. 터미널에서:

```bash
python3 --version
```

`Python 3.14.6` 같은 게 나오면 설치돼 있는 것. 없다면 https://python.org 에서 설치하거나 `brew install python`(Homebrew라는 macOS 패키지 매니저 사용).

주의: macOS에서는 `python`이 아니라 **`python3`**라고 쳐야 하는 경우가 많다. 옛날 Python 2와 구분하기 위한 관례다. (가상환경을 활성화하면 그냥 `python`도 된다 — 아래에서 설명.)

## 1.3 REPL — 대화형으로 실험하기

터미널에 `python3`만 치면 **REPL**(Read-Eval-Print Loop, 한 줄씩 실행해주는 대화창)이 뜬다. 브라우저 콘솔에 JS 치는 것과 같다:

```
>>> 1 + 2
3
>>> "hello".upper()
'HELLO'
>>> exit()      ← 나가기 (또는 Ctrl+D)
```

뭔가 궁금하면 REPL에서 바로 실험해보는 습관이 좋다.

## 1.4 스크립트 실행

`.py` 파일이 Python 소스 파일이다. 실행은:

```bash
python3 파일명.py
```

`node app.js`와 완전히 같은 개념이다.

## 1.5 가상환경(venv) = 프로젝트 전용 node_modules

JS에서 프로젝트마다 `node_modules`가 따로 있듯이, Python도 프로젝트마다 패키지를 격리해야 한다. 그런데 Python은 기본이 **전역 설치**라서(옛날 npm -g처럼), 그대로 쓰면 프로젝트끼리 버전이 충돌한다. 그래서 **가상환경(virtual environment, venv)**을 만든다:

```bash
python3 -m venv .venv
```

풀이하면: "python3야, 내장 모듈 `venv`를 실행해서(`-m venv`), `.venv`라는 폴더에 가상환경을 만들어라." 이러면 `.venv/` 폴더 안에 **이 프로젝트 전용 Python 복사본과 패키지 폴더**가 생긴다. node_modules와 정확히 같은 역할이고, 마찬가지로 git에 올리지 않는다.

가상환경을 쓰는 방법은 두 가지다:

**방법 1 — 직접 경로로 실행** (활성화 불필요):
```bash
.venv/bin/python main.py
.venv/bin/pip install PySide6
```
`.venv/bin/` 안에 가상환경 전용 `python`과 `pip` 실행파일이 있어서, 그걸 콕 집어 쓰는 방식.

**방법 2 — 활성화(activate)**:
```bash
source .venv/bin/activate
```
이러면 프롬프트 앞에 `(.venv)`가 붙고, 이 터미널에서는 그냥 `python`, `pip`이라고만 쳐도 가상환경 것이 실행된다. 터미널을 닫으면 풀리고, `deactivate`로 수동 해제할 수도 있다. (`source`는 "이 스크립트를 현재 셸에 적용해라"라는 셸 명령.)

## 1.6 pip = npm

**pip**은 Python의 패키지 매니저다. 패키지 저장소는 npm registry에 해당하는 **PyPI**(Python Package Index).

```bash
pip install PySide6        # npm install pyside6 에 해당
pip install -r requirements.txt   # npm install (package.json 기반) 에 해당
pip list                   # 설치된 패키지 목록
```

`-r requirements.txt`는 "이 파일에 적힌 목록(**r**equirements)을 읽어 전부 설치해라"라는 뜻이다. 이 프로젝트의 [requirements.txt](requirements.txt):

```
PySide6>=6.8     # Qt GUI 프레임워크 (3장에서 설명)
PyYAML>=6.0      # YAML 파일 파서 (6장에서 설명)
pytest>=8.0      # 테스트 러너 (Jest에 해당)
```

`>=6.8`은 package.json의 `^6.8.0`과 비슷한 버전 조건이다.

## 1.7 이 프로젝트 설치·실행 — 전체 과정 총정리

```bash
# 1. 프로젝트 폴더로 이동
cd /Users/sungraekim/workspaces/python/pyqt-sample

# 2. 가상환경 만들기 (프로젝트당 처음 한 번만)
python3 -m venv .venv

# 3. 의존성 설치 (처음 한 번만)
.venv/bin/pip install -r requirements.txt

# 4. 앱 실행
.venv/bin/python main.py

# (다른 공정 파일로 실행하고 싶으면)
.venv/bin/python main.py 다른공정.yaml

# 테스트 실행 (Jest 돌리는 것에 해당)
.venv/bin/python -m pytest tests/
```

`python -m pytest`의 `-m`은 "설치된 모듈을 스크립트처럼 실행해라"는 옵션이다. `npx jest`와 비슷한 감각.

---

# 2장. Python 문법 — JS 개발자를 위한 속성 과정

이 프로젝트 코드를 읽는 데 필요한 문법만 골라, JS와 나란히 비교한다.

## 2.1 블록은 들여쓰기로

Python은 `{ }`가 없다. **들여쓰기(보통 스페이스 4칸)가 곧 블록**이고, 블록 시작 줄 끝에 `:`을 찍는다.

```python
# Python                              // JavaScript
def greet(name):                      # function greet(name) {
    if name == "kim":                 #   if (name === "kim") {
        return "안녕"                  #     return "안녕";
    return "who?"                     #   }  return "who?";  }
```

- `def` = `function`
- `==` 가 JS의 `===`에 해당 (Python엔 느슨한 비교가 없음)
- 세미콜론 없음, `&&`/`||`/`!` 대신 `and`/`or`/`not`
- `null` 대신 `None`, `true/false` 대신 `True/False` (대문자!)

## 2.2 변수와 타입 힌트

```python
count = 3                 # let count = 3;  (선언 키워드가 아예 없다)
name: str = "kim"         # TypeScript의 name: string = "kim" 과 같은 타입 표기
def add(a: int, b: int) -> int:    # (a: number, b: number): number
    return a + b
```

`: str`, `-> int` 같은 **타입 힌트(type hint)**는 TypeScript의 타입 표기와 똑같은 역할인데, 큰 차이가 하나 있다: **실행 시 강제되지 않는다.** 순수하게 문서화 + 에디터 자동완성용이다. 이 프로젝트 코드에 `list[Step]`, `str | None`(= TS의 `string | null`) 같은 표기가 계속 나온다.

## 2.3 자료형 — JS 대응표

| Python | JS 대응 | 예시 | 특징 |
|---|---|---|---|
| `list` | Array | `[1, 2, 3]` | push는 `.append()` |
| `tuple` | (고정 길이 불변 배열) | `(1, 2, 3)` | **수정 불가**. 좌표처럼 "값 묶음"에 사용 |
| `dict` | Object / Map | `{"a": 1}` | 키 접근은 `d["a"]` 또는 `d.get("a")` |
| `set` | Set | `{1, 2}` | |
| `str` | string | `"hi"` | |
| `bytes` | ArrayBuffer 비슷 | `b"\x01\x02"` | 바이너리 데이터 (5장에서 중요!) |

이 프로젝트에서 **tuple**이 계속 나온다. 3D 좌표 `(x, y, z)`처럼 "개수가 정해진 값 묶음"은 tuple로 표현한다. 불변이라 실수로 좌표를 바꾸는 버그가 원천 차단된다.

**구조 분해**도 JS와 비슷하다:
```python
x, y, z = (1, 2, 3)      # const [x, y, z] = [1, 2, 3]
```

## 2.4 문자열 포매팅

```python
name = "kim"
print(f"안녕, {name}! 1+2={1+2}")     # `안녕, ${name}! 1+2=${1+2}`
```

`f"..."`가 JS의 백틱 template literal이다.

## 2.5 반복문과 컴프리헨션

```python
for item in items:            # for (const item of items)
    print(item)

for i, item in enumerate(items):   # items.forEach((item, i) => ...)
    print(i, item)

for i in range(3):            # for (let i = 0; i < 3; i++)
    print(i)                  # 0, 1, 2
```

**리스트 컴프리헨션(list comprehension)** — Python의 상징적인 문법. JS의 map/filter를 한 줄에 쓰는 것:

```python
doubled = [x * 2 for x in nums]              # nums.map(x => x * 2)
evens   = [x for x in nums if x % 2 == 0]    # nums.filter(x => x % 2 === 0)

# 중첩도 가능 (flatMap):
pairs = [r2 for r in remains for r2 in subtract(r, box)]
# = remains.flatMap(r => subtract(r, box))
```

마지막 형태가 [boolean_ops.py](core/boolean_ops.py)에 실제로 나온다. "remains의 각 r에 대해 subtract(r, box)를 실행하고, 그 결과들을 몽땅 평탄화해 모아라."

## 2.6 함수의 기본값 인자, 키워드 인자

```python
def build_scene(steps, count=None):     # function buildScene(steps, count = null)
    if count is None:
        count = len(steps)              # len() = .length
```

호출할 때 이름을 지정할 수 있다: `build_mesh(boxes=my_boxes)`. React의 named props 같은 가독성을 준다.

## 2.7 클래스 — self가 곧 this

```python
class Counter:
    def __init__(self, start):     # constructor(start)
        self.value = start         # this.value = start

    def add(self, n):              # add(n)  ← 첫 인자 self는 JS의 this
        self.value += n

c = Counter(10)     # new 키워드 없음!
c.add(5)
```

JS와 다른 점 3가지만 기억하자:
1. 생성자 이름이 `__init__` (언더스코어 2개씩. "던더(dunder)"라고 읽는다)
2. 모든 메서드의 첫 매개변수가 `self` — JS의 `this`를 명시적으로 받는 것
3. `new` 없이 `Counter(10)`처럼 호출

`super().__init__(parent)`는 JS의 `super(parent)` — 부모 클래스 생성자 호출이다.

**관례**: 이름이 `_`로 시작하는 속성/메서드(`self._current`, `_rebuild_scene`)는 "내부용이니 밖에서 만지지 마세요"라는 표시다. JS의 `#private`처럼 강제되지는 않고 순수 관례.

## 2.8 dataclass — 데이터 전용 클래스 자동 생성

이 프로젝트의 핵심 문법. `__init__`, 비교, 출력을 자동으로 만들어주는 데코레이터다:

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class AABB:
    min: Vec3
    max: Vec3
```

이 여섯 줄이 TS로 치면:

```typescript
class AABB {
  constructor(readonly min: Vec3, readonly max: Vec3) {}
  // + equals 비교, toString 등 자동
}
```

- `@dataclass`는 **데코레이터(decorator)** — 클래스나 함수를 받아서 기능을 추가해 돌려주는 함수. JS/TS의 데코레이터와 같은 개념이다.
- `frozen=True`는 생성 후 수정 금지(불변 객체). React에서 상태를 불변으로 다루는 것과 같은 철학 — 값이 몰래 바뀌는 버그를 차단한다.

**Enum**도 나온다:

```python
class Action(Enum):
    DEPOSIT = "deposit"
    ETCH = "etch"
```

TS의 `enum Action { DEPOSIT = "deposit", ... }`와 같다. `Action("deposit")`으로 문자열 → enum 변환이 되고, 없는 값이면 에러가 난다(YAML 검증에 활용).

## 2.9 모듈과 import

```python
from core.model import AABB, Step      # import { AABB, Step } from "./core/model"
from pathlib import Path               # 표준 라이브러리에서 import
import struct                          # import * as struct from "struct" 느낌
```

- 폴더가 곧 패키지다. `core/model.py` → `core.model`로 import. (경로 구분자가 `/`가 아니라 `.`)
- 폴더 안의 `__init__.py`(빈 파일이어도 됨)는 "이 폴더는 패키지입니다"라는 표시. package.json의 존재 표시와 비슷한 역할.
- JS와 결정적 차이: **import는 실행이다.** 모듈을 import하는 순간 그 파일의 최상위 코드가 한 번 실행된다. [main.py](main.py)에서 `from bridge import decor_geometry`를 하는 이유가 바로 "그 파일 안의 QML 등록 코드를 실행시키기 위해서"다.

## 2.10 예외 처리

```python
try:
    process = load_process(path)
except ProcessFileError as e:      # catch (e) — 단, 타입별로 잡을 수 있다!
    load_error = str(e)
finally:
    del engine                     # finally 동일

raise ProcessFileError("메시지")    # throw new ProcessFileError("메시지")
```

JS보다 좋은 점: `except ProcessFileError`처럼 **특정 에러 타입만 골라서** 잡을 수 있다. 예상한 에러(YAML 문법 오류)는 잡아서 화면에 보여주고, 예상 못 한 버그는 그대로 크래시시켜 원인을 드러낸다.

## 2.11 struct와 bytes — 바이너리 만들기

5장에서 GPU에 데이터를 보낼 때 쓴다. 프론트엔드의 `ArrayBuffer` + `DataView`/`Float32Array`에 정확히 대응된다:

```python
import struct
data = struct.pack("<6f", 1.0, 2.0, 3.0, 0.0, 1.0, 0.0)
# "<6f" = 리틀엔디언(<)으로 float32(f) 6개를 연달아 pack
# JS로 치면: new Float32Array([1,2,3,0,1,0]).buffer
```

- `f` = float32 (4바이트), `I` = uint32 (4바이트)
- `<` = 리틀엔디언(little-endian): 멀티바이트 숫자를 낮은 자리부터 저장하는 바이트 순서. 요즘 CPU/GPU의 표준이라 그냥 관례로 붙인다고 생각하면 된다.
- 결과는 `bytes`(불변 바이너리). 조립 중엔 `bytearray`(가변)를 쓰고 마지막에 `bytes()`로 굳힌다 — 문자열 조립할 때 배열에 push하고 join하는 패턴과 같다.

---

# 3장. Qt와 QML — 데스크톱의 프론트엔드

## 3.1 Qt, PySide6, QtQuick, QML — 용어 정리

- **Qt**(큐트라고 읽는다): 30년 역사의 크로스플랫폼 GUI 프레임워크. C++로 만들어졌고, 창·버튼·그래픽·3D까지 다 있다. 데스크톱 세계의 "브라우저 + React + Three.js 통합 패키지"라고 보면 된다.
- **PySide6**: Qt(버전 6)를 Python에서 쓰게 해주는 공식 바인딩(binding). "바인딩"이란 C++ 라이브러리를 Python 함수/클래스로 감싼 것. `pip install PySide6` 하나로 Qt 전체가 들어온다.
- **QtQuick**: Qt의 모던 UI 엔진 (GPU 가속, 애니메이션 친화).
- **QML**: QtQuick의 UI를 기술하는 **선언형 언어**. 이게 우리가 배울 것.
- **QtQuick3D**: QtQuick 위에 3D 씬을 얹는 모듈. 웹으로 치면 `<canvas>` + Three.js 포지션.

정리하면: **Python(로직) + QML(화면) 조합은, Node 백엔드 + React 프론트 조합의 데스크톱 버전**이다. 이 비유가 이 문서 전체를 관통한다.

## 3.2 QML 첫인상 — JSON을 닮은 UI 트리

QML 파일은 이렇게 생겼다:

```qml
import QtQuick

Rectangle {                    // <div>
    width: 200
    height: 100
    color: "#10162a"

    Text {                     //   <span> — 중첩 = DOM 트리
        text: "Hello"
        color: "white"
        anchors.centerIn: parent
    }

    MouseArea {                //   클릭 영역 (이벤트 리스너 붙일 투명 레이어)
        anchors.fill: parent
        onClicked: console.log("clicked!")   // ← 여기 안은 그냥 JavaScript!
    }
}
```

읽는 법:
- `타입이름 { 프로퍼티: 값 }` — HTML 태그 + 인라인 스타일을 합친 느낌
- 중첩이 곧 부모-자식 트리 (DOM과 동일)
- **`on프로퍼티이름` 핸들러 안의 코드는 진짜 JavaScript다.** QML의 스크립트 언어가 JS라서, 프론트엔드 개발자는 이 부분을 공짜로 먹고 들어간다.
- `id: something`을 붙이면 다른 곳에서 그 이름으로 참조할 수 있다 (`document.getElementById` 없이 변수처럼 바로 접근)

## 3.3 프로퍼티 바인딩 — QML의 심장

**QML에서 가장 중요한 개념.** 프로퍼티에 값 대신 **표현식**을 쓰면, 표현식 안에서 참조한 값이 바뀔 때마다 **자동으로 재평가**된다:

```qml
Rectangle {
    width: parent.width / 2    // 부모 너비가 바뀌면 이 너비도 자동으로 따라감
}
Text {
    text: "Step " + controller.currentStep + " / " + controller.stepCount
    // controller.currentStep이 바뀌면 이 문장이 저절로 다시 그려진다
}
```

React로 치면 컴포넌트 리렌더, Vue로 치면 computed인데, QML은 **의존성을 프로퍼티 단위로 추적**해서 바뀐 것만 갱신한다. `setState`도, 리렌더 함수도 없다. 선언해두면 끝.

주의할 함정 하나: 바인딩된 프로퍼티에 나중에 `=`로 값을 대입하면 **바인딩이 끊긴다**(그 순간부터 그냥 정적 값). 이 프로젝트의 [OrbitCameraRig.qml](qml/OrbitCameraRig.qml)에서 카메라 초기값을 바인딩이 아니라 `Component.onCompleted`(마운트 시점 훅, React의 useEffect(..., [])에 해당)에서 복사해 두는 이유가 이것 때문이다.

## 3.4 시그널과 핸들러

QML의 모든 프로퍼티는 값이 바뀔 때 **시그널(signal)**을 쏜다. `onClicked`, `onPositionChanged`, `onWheel` 같은 핸들러는 그 시그널을 받는 리스너다. `addEventListener("click", ...)`를 선언형으로 쓰는 것.

```qml
MouseArea {
    onPressed: (mouse) => { lastX = mouse.x }        // 화살표 함수 그대로!
    onPositionChanged: (mouse) => { /* 드래그 처리 */ }
}
```

## 3.5 배치 — anchors와 Layout

CSS 포지셔닝에 해당하는 두 가지 방식:

**anchors** — 절대 위치 지정의 선언형 버전:
```qml
anchors.fill: parent            // position: absolute; inset: 0
anchors.centerIn: parent        // 부모 정중앙
anchors.right: parent.right     // 오른쪽 모서리를 부모 오른쪽에 붙임
anchors.margins: 12             // 붙일 때 여백
```

**Layout** — flexbox에 해당:
```qml
RowLayout {                     // display: flex; flex-direction: row
    ColumnLayout { ... }        // flex-direction: column
}
```
Layout의 자식은 `Layout.fillWidth: true`(= `flex-grow: 1`), `Layout.preferredWidth: 280`(= `flex-basis: 280px`) 같은 첨부 프로퍼티로 크기를 선언한다. [Main.qml](qml/Main.qml)이 정확히 이 구조다: RowLayout 안에 고정폭 StepPanel + 나머지를 채우는 Viewport3D.

## 3.6 ListView — model과 delegate

목록 UI의 정석. React에서 `items.map(item => <Row {...item}/>)` 하던 것을 QML은 model/delegate로 선언한다:

```qml
ListView {
    model: controller.stepModel        // 데이터 (Python이 준다 — 4장에서!)
    delegate: Rectangle {              // 항목 하나를 그리는 템플릿 컴포넌트
        required property string name  // model의 role을 props처럼 받는 선언
        required property bool done
        Text { text: name }
    }
}
```

`required property`가 React의 props 선언에 해당한다. model이 가진 **role**(필드)들이 여기 꽂힌다. ListView는 화면에 보이는 항목만 delegate를 생성하는 가상 스크롤(react-window에 해당)을 기본으로 해준다.

## 3.7 이 프로젝트의 QML 파일 구성

| 파일 | 역할 | 웹 비유 |
|---|---|---|
| [Main.qml](qml/Main.qml) | 창, 레이아웃, 키보드 단축키 | App.tsx + 라우팅 껍데기 |
| [StepPanel.qml](qml/StepPanel.qml) | 좌측 스텝 리스트 + 내비게이션 버튼 | Sidebar 컴포넌트 |
| [Viewport3D.qml](qml/Viewport3D.qml) | 3D 씬 (조명, 재질, 그리드, 마우스 입력) | Three.js 캔버스 래퍼 |
| [OrbitCameraRig.qml](qml/OrbitCameraRig.qml) | 궤도 카메라 (회전/줌/팬) | Three.js의 OrbitControls |

`Rectangle`처럼 파일 이름(**대문자 시작**)이 곧 컴포넌트 이름이다. 같은 폴더의 `StepPanel.qml`은 다른 QML에서 그냥 `StepPanel { }`로 쓴다. 파일 = 컴포넌트라는 점이 React의 관례와 같다.

---

# 4장. Python과 QML의 연결 — 이 프로젝트의 아키텍처

## 4.1 대원칙: Python = 상태와 로직, QML = 순수 뷰

이 프로젝트의 아키텍처를 웹으로 번역하면:

```
Python (controller.py)        ≈  백엔드 API + Redux 스토어
QML                           ≈  React 컴포넌트 (상태 없음, 표시만)
Property + Signal             ≈  스토어 구독 (자동 리렌더)
Slot 호출                      ≈  dispatch(action) / API 호출
```

**단방향 데이터 흐름**(Flux 패턴과 동일):

```
[유저 클릭] → QML이 controller.selectStep(2) 호출   (dispatch)
           → Python이 상태 변경 + 씬 재계산           (reducer + 로직)
           → Signal 발사 "currentStep 바뀜"           (스토어 구독 통지)
           → QML 바인딩 자동 재평가 → 화면 갱신        (리렌더)
```

QML은 스텝 목록도, 현재 스텝 번호도, 버튼 활성화 여부도 **저장하지 않는다**. 전부 Python에 물어보는 바인딩만 있다. 상태가 한 곳(Python)에만 있으니 "화면과 데이터가 어긋나는" 버그가 구조적으로 불가능하다.

## 4.2 QObject — Qt 세계의 컴포넌트 베이스

**QObject**는 Qt의 모든 것의 조상 클래스다. QObject를 상속해야 프로퍼티/시그널/슬롯 시스템(= QML과 대화하는 능력)을 쓸 수 있다. `ProcessController`, `MaterialLayer`, `StepListModel` 전부 QObject의 후손이다.

부가 기능으로 **부모-자식 소유권**이 있다: QObject 생성 시 부모를 지정하면, 부모가 파괴될 때 자식도 자동 파괴된다 (메모리 관리가 트리 단위로 묶임). DOM 노드 제거 시 자식들도 사라지는 것과 비슷한 감각.

## 4.3 Property + Signal — Python 값을 QML 바인딩 가능하게

[controller.py](bridge/controller.py)의 실제 코드:

```python
class ProcessController(QObject):
    currentStepChanged = Signal()          # ① 시그널 선언 (이벤트 채널 하나 만들기)

    @Property(int, notify=currentStepChanged)   # ② QML에 노출되는 프로퍼티
    def currentStep(self) -> int:
        return self._current

    def _set_current(self, value):
        self._current = value
        self._rebuild_scene()
        self.currentStepChanged.emit()     # ③ "바뀌었다!" 방송 → QML 바인딩 재평가
```

- `@Property(int, notify=currentStepChanged)` — "이 게터를 QML에서 `controller.currentStep`으로 읽을 수 있게 하고, `currentStepChanged` 시그널이 울리면 이 값을 쓰는 모든 바인딩을 재평가해라."
- `emit()`은 이벤트 발사. Node의 `emitter.emit("change")`와 같다.
- `notify` 없는 `@Property(..., constant=True)`는 "절대 안 바뀌는 값"(예: `stepCount`) — 바인딩 추적을 생략해 효율적이다.

**핵심 규칙: 값이 바뀌는 프로퍼티에는 반드시 notify 시그널이 있어야 하고, 값을 바꿀 때 반드시 emit해야 한다.** emit을 빼먹으면? Python 값은 바뀌었는데 화면은 옛날 값 — React에서 state를 직접 mutate해서 리렌더가 안 되는 버그와 똑같은 증상이 난다.

## 4.4 Slot — QML이 호출할 수 있는 메서드

```python
@Slot(int)
def selectStep(self, index: int) -> None:
    self._set_current(index + 1)
```

`@Slot(인자타입)`을 붙이면 QML의 JS에서 `controller.selectStep(3)`처럼 직접 호출할 수 있다. 프론트가 호출하는 API 엔드포인트라고 생각하면 된다. 이 프로젝트의 슬롯 전체: `selectStep(i)`, `goFirst()`, `goPrev()`, `goNext()`, `goLast()` — QML이 Python에 영향을 줄 수 있는 통로는 이 다섯 개가 전부다. 통로가 좁고 명시적이라 데이터 흐름을 추적하기 쉽다.

## 4.5 컨텍스트 프로퍼티 — 전역 주입

[main.py](main.py)에서:

```python
engine.rootContext().setContextProperty("controller", controller)
```

이러면 **모든 QML 파일에서** `controller`라는 전역 이름을 쓸 수 있다. React의 Context Provider를 앱 루트에 감싼 것과 같다. (남용하면 전역변수 지옥이 되지만, 이 앱은 `controller`와 `loadError` 딱 2개만 주입한다.)

## 4.6 QAbstractListModel — 목록 데이터의 정석

스텝 목록을 왜 그냥 배열(list)로 안 주고 [step_model.py](bridge/step_model.py)의 `StepListModel`이라는 클래스로 줄까?

QML ListView가 요구하는 **모델 프로토콜** 때문이다. 모델은 세 가지 질문에 답해야 한다:

```python
class StepListModel(QAbstractListModel):
    def rowCount(self, parent):   # ① 몇 줄이냐?
        return len(self._steps)

    def roleNames(self):          # ② 각 줄에 어떤 필드(role)가 있냐?
        return {self.NameRole: b"name", self.DoneRole: b"done", ...}

    def data(self, index, role):  # ③ i번째 줄의 이 role 값은 뭐냐?
        step = self._steps[index.row()]
        if role == self.NameRole:
            return step.name
        ...
```

**role**은 "열 이름"이다. delegate의 `required property string name`이 여기서 선언한 `b"name"` role과 연결된다. (`b"..."`는 bytes 리터럴 — Qt 내부 형식이 바이트 문자열이라 그렇다. 그냥 관례.)

갱신 통지가 백미다. 현재 스텝이 바뀌면:

```python
def set_current(self, current):
    self._current = current
    self.dataChanged.emit(첫줄, 마지막줄, [self.DoneRole, self.CurrentRole])
```

"이 범위 줄들의 **done과 isCurrent role만** 바뀌었다"고 알리면, ListView는 해당 delegate의 해당 바인딩만 다시 그린다. 리스트 전체 리렌더가 아니라 부분 갱신 — React에서 key 잘 쓰고 memo 잘 붙인 리스트가 하는 최적화를 프로토콜 차원에서 해주는 것이다.

## 4.7 마지막 퍼즐: 지오메트리도 프로퍼티로

3D 메시 데이터(5장)도 같은 패턴으로 넘어간다. `MaterialLayer`(재질 하나 = 색 + 투명도 + 지오메트리)들을 `controller.layers`로 노출하고, QML은:

```qml
Repeater3D {                       // 배열.map() 의 3D 버전
    model: controller.layers
    Model {                        // 3D 오브젝트 (5장에서 설명)
        geometry: modelData.geometry      // Python이 소유한 지오메트리를 참조만
        materials: PrincipledMaterial {
            baseColor: modelData.color
            opacity: modelData.opacity
        }
    }
}
```

Python이 지오메트리 내용물을 갈아끼우면(`set_mesh`) 화면이 자동 갱신된다. QML은 끝까지 데이터를 소유하지 않는다.

## 4.8 그런데 데이터는 뭘로 주고받나? — HTTP가 없는 이유

웹 개발자의 자연스러운 질문: "프론트(QML)와 백엔드(Python)면 HTTP 아닌가?"

답: **통신 계층이 아예 없다. 같은 프로세스, 같은 메모리이기 때문이다.** HTTP가 필요한 건 브라우저와 서버가 별개 프로세스(별개 컴퓨터)라 메모리를 공유하지 못해서다. 이 앱은 `python main.py` 프로세스 하나 안에 Python 인터프리터, QML 엔진, QML용 JS 엔진(V4 — Node도 브라우저도 아닌 Qt 자체 엔진), 렌더러가 전부 들어 있다.

그래서:
- QML이 `controller.selectStep(2)` 호출 → Python 메서드가 **직접 호출**된다 (ns~µs, 네트워크 왕복 없음)
- 프로퍼티 읽기 → Python 게터 함수 직접 실행
- `emit()` → 연결된 바인딩이 콜백으로 재평가

React 컴포넌트가 같은 런타임 안의 스토어 메서드를 부르는 것에 가깝다. 프론트↔백엔드가 아니라 **한 앱 안의 두 모듈**이다.

직렬화는 없지만 **타입 변환(marshalling)**은 경계에서 자동으로 일어난다:

| Python | QML(JS) | 방식 |
|---|---|---|
| str / int / float / bool | string / number / boolean | 값 변환 |
| list / dict | Array / Object | 복사 |
| QObject (controller 등) | 객체 참조 | **포인터 전달 — 복사 없음** |
| bytes / QByteArray (메시 버퍼) | — | 참조 전달 |

정점 버퍼 같은 큰 바이너리가 JSON 인코딩 없이 포인터로 넘어가 GPU까지 직행하는 것이 이 구조의 성능 비결이다. QObject가 참조로 넘어가기 때문에 "누가 소멸시키나"(소유권) 문제가 생기고, [controller.py](bridge/controller.py)의 `setObjectOwnership(CppOwnership)`이 그 대응이다.

슬롯 호출은 기본 **동기**다 — `selectStep()`이 씬 재계산을 마치고 리턴할 때까지 기다린다. `await fetch()`가 필요 없는 세계. (계산이 수 초 걸린다면 UI가 얼어붙으므로 그때는 스레드로 분리해야 하지만, 이 앱은 µs 단위라 불필요.)

정리 — 언제 무엇이 필요한가:
- **같은 프로세스** (이 앱): 함수 호출, 통신 계층 불필요
- **다른 프로세스, 같은 컴퓨터** (Electron main↔renderer): IPC
- **다른 컴퓨터** (웹 프론트 + Python 서버): HTTP/WebSocket + JSON

---

# 5장. 3D 그래픽스 첫걸음

이 장은 이 프로젝트가 아니어도 평생 쓰는 3D 기초다. WebGL/Three.js를 만져봤다면 익숙할 텐데, 안 만져봤다고 가정하고 간다.

## 5.1 GPU는 삼각형밖에 모른다

화면의 모든 3D 물체는 결국 **삼각형(triangle)**의 집합이다. 구도, 캐릭터도, 우리의 반도체 박스도 전부 삼각형으로 쪼개진다. 왜 삼각형인가? **세 점은 항상 한 평면 위에 있어서**(네 점부터는 뒤틀릴 수 있다) GPU가 초고속으로 처리할 수 있는 유일한 다각형이기 때문이다.

렌더링 파이프라인의 큰 그림:

```
정점 목록(3D 좌표들) → [카메라 변환] → 화면상 위치 → [래스터라이즈] → 픽셀 → [조명 계산] → 색
```

- **래스터라이즈(rasterize)**: 삼각형이 화면의 어느 픽셀들을 덮는지 계산해 채우는 과정.
- 우리가 할 일: **정점 목록을 만들어서 GPU에 넘겨주는 것까지.** 나머지는 QtQuick3D(내부적으로 Metal/Vulkan 같은 그래픽 API)가 한다.

## 5.2 정점(vertex) — 위치 + 법선

**정점**은 삼각형의 꼭짓점이다. 이 프로젝트의 정점 하나는 숫자 6개다:

```
(x, y, z,  nx, ny, nz)
 └─위치─┘  └──법선──┘     float32 × 6 = 24바이트
```

**법선(normal)**은 "이 표면이 향하는 방향"을 나타내는 길이 1짜리 화살표(단위 벡터)다. 조명 계산의 핵심 재료다: **표면이 빛을 정면으로 받으면 밝고, 비스듬히 받으면 어둡다.** GPU는 `밝기 ≈ 법선과 빛 방향의 내적(dot product)`으로 이걸 계산한다. 스크린샷에서 박스의 윗면·앞면·옆면 밝기가 다 다른 것이 바로 법선 덕분이다. 법선이 없거나 엉터리면 입체감이 죽는다.

## 5.3 왜 박스 하나가 정점 24개인가 (8개가 아니라)

박스의 기하학적 꼭짓점은 8개다. 그런데 우리는 24개를 만든다. 왜?

**한 꼭짓점에서 세 면이 만나는데, 세 면의 법선이 전부 다르기 때문이다.** 예를 들어 오른쪽-위-앞 꼭짓점은:

- 윗면의 일원일 때 법선 (0, 1, 0)
- 앞면의 일원일 때 법선 (0, 0, 1)
- 오른면의 일원일 때 법선 (1, 0, 0)

정점 = 위치 **+ 법선**이므로, 위치가 같아도 법선이 다르면 다른 정점이다. 그래서 **면마다 독립된 정점 4개** × 6면 = 24개. 이렇게 하면 면과 면의 경계가 칼같이 꺾여 보인다(**플랫 셰이딩**, 각진 물체에 적합). 반대로 구(sphere)처럼 매끈한 물체는 법선을 공유시켜 부드럽게 보이게 한다(스무스 셰이딩).

## 5.4 인덱스(index) — 정점 재사용 목록

한 면(사각형)은 삼각형 2개다. 정점 4개를 놓고, "몇 번 정점들로 삼각형을 만들지" 번호로 지정한다:

```
정점:  0 ── 1        삼각형 1: (0, 1, 2)
       │ ╲  │        삼각형 2: (0, 2, 3)
       3 ── 2        → 인덱스 6개로 사각형 완성 (정점은 4개만)
```

인덱스가 없으면 삼각형마다 정점 3개를 복제해야 한다(사각형에 6개). 인덱스 덕에 4개로 끝난다. 인덱스는 **uint32**(부호 없는 32비트 정수)로 저장한다. 박스 = 6면 × 삼각형 2 × 3 = **인덱스 36개**.

이 프로젝트 어디서 확인? [mesh.py](core/mesh.py)의 `build_mesh()`, 그리고 [tests/test_mesh.py](tests/test_mesh.py)의 "단일 박스 = 정점 24 / 인덱스 36" 테스트.

## 5.5 와인딩(winding)과 백페이스 컬링 — 정점 순서가 중요한 이유

삼각형의 정점 나열 순서에는 방향이 있다. 카메라에서 봤을 때 **반시계 방향(CCW, counter-clockwise)으로 감기면 앞면**, 시계 방향이면 뒷면으로 간주한다 (오른손 법칙).

GPU는 기본적으로 **뒷면을 그리지 않는다** — 이게 **백페이스 컬링(back-face culling)**. 닫힌 물체의 안쪽 면은 어차피 안 보이니 절반을 공짜로 절약하는 최적화다.

함정: 정점 순서를 잘못 감으면 **멀쩡한 면이 뒷면 판정을 받아 투명하게 사라진다.** 3D 입문자가 겪는 "면이 뻥 뚫려 보여요" 버그의 90%가 이것이다. 그래서 [mesh.py](core/mesh.py)는 사각형 모서리를 나열한 뒤 외적(cross product) 방향을 확인해 법선과 어긋나면 순서를 뒤집고, [test_mesh.py](tests/test_mesh.py)에는 "모든 삼각형의 기하학적 방향 == 저장된 법선" 자동 검증 테스트까지 있다.

## 5.6 바이너리 버퍼 — GPU에 보내는 소포

GPU에는 객체나 JSON을 못 보낸다. **연속된 바이트 덩어리(버퍼)**만 보낼 수 있다. 프론트엔드의 WebGL과 완전히 같은 개념이다:

| 개념 | WebGL/JS | 이 프로젝트 (Python/Qt) |
|---|---|---|
| 바이트 덩어리 | ArrayBuffer | `bytes` / `QByteArray` |
| float 배열 만들기 | Float32Array | `struct.pack("<6f", ...)` |
| GPU에 업로드 | gl.bufferData() | `setVertexData()` |
| 데이터 배치 설명 | gl.vertexAttribPointer() | `addAttribute(...)` |

정점 버퍼의 실제 메모리 배치:

```
바이트: 0        12       24       36       48
        [x y z] [nx ny nz][x y z] [nx ny nz] ...
        └── 정점 0 (24바이트) ──┘└── 정점 1 ──┘
```

- **stride(스트라이드)** = 정점 하나의 바이트 크기 = 24. "다음 정점은 24바이트 뒤에 있어"라고 GPU에 알려주는 값.
- **offset(오프셋)** = 정점 안에서 각 속성의 시작 위치. 위치는 0, 법선은 12.

[geometry.py](bridge/geometry.py)의 `ProcessGeometry`가 하는 일이 정확히 이 "소포 포장 설명서" 작성이다:

```python
self.setStride(24)
self.addAttribute(PositionSemantic, 0,  F32Type)   # 0바이트부터 float32 → 위치
self.addAttribute(NormalSemantic,   12, F32Type)   # 12바이트부터 float32 → 법선
self.addAttribute(IndexSemantic,    0,  U32Type)   # 인덱스 버퍼는 uint32
self.setVertexData(QByteArray(mesh.vertex_data))   # 실제 바이트 업로드
```

`update()`를 호출하면 QtQuick3D가 "지오메트리 바뀌었네" 하고 다음 프레임에 반영한다.

## 5.7 좌표계 — y가 위냐 z가 위냐

3D 좌표계는 "어느 축이 위쪽인가"부터 정해야 한다. 이 프로젝트엔 두 세계가 공존한다:

- **YAML (z-up)**: 반도체 공정 문서는 웨이퍼 단면도라서 z가 높이(쌓는 방향)인 게 관례.
- **QtQuick3D (y-up)**: 화면 위쪽이 +y, 오른쪽이 +x, 화면 밖으로 나오는 방향이 +z인 **오른손 좌표계**. (오른손 엄지=x, 검지=y, 중지=z로 기억.)

변환은 간단하다 — y와 z를 맞바꾼다: `(x, y, z) → (x, z, y)`. 중요한 건 **이 변환이 [yaml_loader.py](core/yaml_loader.py) 딱 한 곳에서만 일어난다**는 설계다. 그 아래의 모든 코드(불리언 연산, 메시, 렌더링)는 y-up 세계만 안다. 단위 변환을 API 경계 한 곳에서 끝내는 것과 같은 원칙.

## 5.8 카메라 — 원근 투영

**PerspectiveCamera(원근 카메라)**는 사람 눈처럼 멀수록 작게 보이게 투영한다. 주요 파라미터:

- **FOV(field of view, 시야각)**: 렌즈 광각/망원에 해당
- **clipNear / clipFar**: 이 거리보다 가깝거나 먼 것은 아예 안 그림 (절두체 범위)

## 5.9 오르빗 카메라 — Node 계층의 마법

**오르빗(orbit) 카메라**: 한 점(타깃)을 중심으로 카메라가 궤도를 도는 방식. 3D 뷰어의 표준 조작이다 (Three.js OrbitControls에 해당).

[OrbitCameraRig.qml](qml/OrbitCameraRig.qml)의 구현이 우아한데, 삼각함수를 거의 안 쓰고 **Node(빈 3D 오브젝트, Three.js의 Group) 3단 중첩**으로 해결한다:

```
rig Node        (위치 = 타깃 지점, y축 회전 = yaw 좌우각)
 └─ pitch Node  (x축 회전 = pitch 상하각)
     └─ Camera  (z축으로 distance만큼 뒤로 물러남)
```

부모의 회전이 자식에 누적 적용되므로, `yaw`/`pitch`/`distance` 숫자 세 개만 바꾸면 카메라가 궤도를 돈다. 회전 행렬을 QtQuick3D가 다 해주는 것.

- 마우스 좌드래그 → yaw/pitch 증감 (pitch는 ±85°로 제한 — 꼭대기를 넘어가면 뒤집히므로)
- 휠 → distance에 지수 배율 (가까울수록 미세하게, 멀수록 크게 — 조작감을 일정하게)
- 우드래그 → rig의 position(타깃) 이동 = 팬(pan)

## 5.10 조명과 재질

- **DirectionalLight(방향광)**: 태양처럼 한 방향에서 평행하게 쏟아지는 빛. 이 앱은 주광 1 + 반대쪽 보조광 1(그림자 진 쪽이 떡지지 않게).
- **PrincipledMaterial**: 물리 기반(PBR) 표준 재질. `baseColor`(색), `roughness`(거칠기 — 낮으면 반질), `opacity`(불투명도)를 선언하면 조명과 알아서 상호작용한다. Three.js의 MeshStandardMaterial에 해당.

**반투명(alpha blending)**은 골칫거리다. 반투명 픽셀은 "내 색 × α + 뒤의 색 × (1−α)"로 섞는데, **뒤에 뭐가 있는지에 따라 결과가 달라지므로 그리는 순서가 중요**해진다. 게다가 물체 내부에 불필요한 면이 남아 있으면 그게 다 비쳐 보인다 — 6장의 "내부 면 제거"가 필요한 진짜 이유. 산화막(oxide)의 opacity가 0.55라서 이 프로젝트에서 즉시 체감된다.

---

# 6장. 핵심 알고리즘 — 불리언 연산과 내부 면 제거

이 프로젝트의 "머리"에 해당하는 부분. 전부 [core/](core/) 폴더의 순수 Python이고 Qt와 무관하므로, 이 장은 코드를 열어놓고 따라 읽기 좋다.

## 6.1 AABB — 박스 두 점 표현법

**AABB(Axis-Aligned Bounding Box, 축 정렬 박스)**: 모든 면이 x/y/z 축과 수직인 직육면체. 기울어질 수 없기 때문에 **최소 꼭짓점(min)과 최대 꼭짓점(max) 두 점**이면 완전히 표현된다:

```python
@dataclass(frozen=True)
class AABB:
    min: Vec3   # (x0, y0, z0) — 왼쪽·아래·뒤
    max: Vec3   # (x1, y1, z1) — 오른쪽·위·앞
```

AABB의 초능력: **모든 연산이 축별 1차원 구간 비교로 쪼개진다.** 두 박스가 겹치는지 = "x구간이 겹치고 AND y구간이 겹치고 AND z구간이 겹치는가". 교집합 = 축별로 `[max(min끼리), min(max끼리)]`. 임의로 회전한 도형이면 훨씬 어려운 계산이, 축 정렬 덕에 초등 산수가 된다. 반도체처럼 "쌓고 파는" 구조엔 AABB만으로 충분하다.

## 6.2 박스 − 박스 = 최대 6조각

[boolean_ops.py](core/boolean_ops.py)의 `subtract(a, b)`. 박스에서 박스를 빼면 남는 모양은 일반적으로 박스가 아니다. 하지만 **작은 박스 여러 개로 조각내기**는 가능하다. 방법: 교집합을 기준으로 축을 하나씩 처리하며 "교집합 바깥 부분"을 잘라낸다.

```
1단계 (X축): a에서 교집합보다 왼쪽 슬랩, 오른쪽 슬랩을 잘라냄   → 최대 2조각
2단계 (Y축): 남은 가운데 기둥에서 아래/위 슬랩을 잘라냄        → 최대 2조각
3단계 (Z축): 남은 부분에서 앞/뒤 슬랩을 잘라냄                → 최대 2조각
남은 것 = 정확히 교집합 = 빼려던 부분 → 버림
```

2D 그림 (Z 생략, X→Y 순서):

```
   ┌─────────────┐          ┌──┬───────┬──┐          ┌──┬───────┬──┐
   │      a      │          │  │       │  │          │  │ ↑위   │  │
   │   ┌─────┐   │   X축    │왼│ 가운데 │오│   Y축    │왼├───────┤오│
   │   │ a∩b │   │  ─────→  │  │  기둥  │  │  ─────→  │  │ (a∩b) │  │
   │   └─────┘   │          │  │       │  │          │  ├───────┤  │
   └─────────────┘          └──┴───────┴──┘          └──┴─↓아래──┴──┘
                                                     → 2D는 최대 4조각, 3D는 6조각
```

이 방식의 결정적 성질 두 가지 (테스트로 증명되어 있다):
1. **조각끼리 절대 겹치지 않는다** — 한 축을 처리할 때마다 영역을 좁혀 들어가므로
2. **부피 보존**: 조각 부피의 합 = 원본 − 교집합

씬 전체가 "서로 겹치지 않는 박스들의 집합"이라는 불변식(invariant)이 이 성질에서 나온다.

## 6.3 Deposit — 먼저 온 놈이 임자

증착(deposit)은 **빈 공간만 채운다**. 새 박스에서 기존 조각을 전부 빼고, 남은 것만 추가한다:

```python
def deposit(existing, new_box, material):
    remains = [new_box]
    for piece in existing:
        remains = subtract_all(remains, piece.box)   # 기존 조각과 겹치는 부분 제거
    return existing + [Piece(box, material) for box in remains]
```

이래서 "트렌치를 판 뒤 같은 크기로 deposit하면 트렌치만 정확히 채워지는" 동작이 나온다 — 트렌치 밖 공간은 기존 재료가 차지하고 있어 빼기에서 다 사라지기 때문이다. Metal Fill 스텝이 정확히 이 원리다.

## 6.4 Etch — 재질 불문 전부 깎기

식각(etch)은 반대로 **기존 모든 조각에서** etch 박스를 뺀다:

```python
def etch(existing, etch_box):
    return [Piece(r, p.material) for p in existing for r in subtract(p.box, etch_box)]
```

한 번의 etch로 실리콘도 산화막도 한꺼번에 깎인다 (Trench Etch가 산화막을 뚫고 실리콘까지 파고드는 이유).

## 6.5 내부 면 제거 — 이 프로젝트의 하이라이트

문제 상황: 불리언 연산을 거치면 하나의 재료 덩어리가 여러 박스 조각으로 쪼개진다. 각 조각이 자기 6면을 다 그리면, **조각과 조각이 맞닿은 자리에 보이지 않아야 할 벽이 생긴다.** 불투명이면 티가 덜 나지만, 반투명(산화막!)이면 내부 벽이 훤히 비쳐 지저분해진다.

해결 원리: **같은 평면 위에서 법선이 서로 반대인 두 면이 겹치는 영역 = 물체 내부다.**

```
  ┌───────┬───────┐     조각 A의 오른면(법선 →)과
  │   A   →←  B   │     조각 B의 왼면(법선 ←)이 같은 평면에서 겹침
  └───────┴───────┘     → 겹친 만큼 양쪽 다 제거
```

[mesh.py](core/mesh.py)의 `visible_faces()` 알고리즘:

1. 모든 박스의 6면을 수집하고, `(법선 축, 평면 좌표)`로 그룹핑 — 같은 평면 위의 면끼리 모은다
2. 각 평면에서 법선 + 방향 면들과 − 방향 면들을 나눈다
3. 서로 반대 방향 면들끼리 **2D 사각형 차집합**으로 겹친 영역을 도려낸다

**왜 "같은 면 쌍 삭제"가 아니라 2D 차집합인가?** 크기가 다른 조각이 맞닿으면 면이 **부분적으로만** 겹치기 때문이다:

```
  ┌───────────┐             큰 조각의 오른면은 100인데
  │     A     ├────┐        작은 조각의 왼면은 60만 겹침
  │           │ B  │        → A의 면에서 60만 도려내고 40은 남겨야 한다
  │           ├────┘        (통째로 지우면 구멍이 뚫린다!)
  └───────────┘
```

2D 사각형 차집합(`subtract_rect`)은 6.2의 3D 슬라이스 알고리즘의 2D 버전(최대 4조각)이다. **같은 아이디어를 차원만 낮춰 재사용** — 이 대칭성이 이 코드베이스에서 가장 아름다운 부분이니 두 함수를 나란히 놓고 비교해보길.

부동소수점 주의: 계산 오차로 5.0이 4.9999...가 될 수 있어, 평면 좌표를 반올림한 값으로 그룹핑한다(`round(plane, 6)`). JS에서 `0.1 + 0.2 !== 0.3` 문제와 같은 이슈의 실전 대응이다.

## 6.6 YAML — 사람 친화적 JSON

**YAML**은 JSON과 같은 "데이터 표현 언어"인데 사람이 읽고 쓰기 편한 문법이다. 들여쓰기 = 중첩, `-` = 배열 항목, `키: 값` = 객체:

```yaml
steps:                                      # { "steps": [
  - name: "Trench Etch"                     #   { "name": "Trench Etch",
    action: etch                            #     "action": "etch",
    box: { min: [30, 30, 10], max: [70, 70, 35] }   # "box": {...} },
```

`yaml.safe_load()` = `JSON.parse()`. (`safe_`가 붙는 이유: 일반 load는 임의 Python 객체 생성이 가능해 보안 구멍이 된다. 항상 safe_load를 쓴다.)

[yaml_loader.py](core/yaml_loader.py)는 파싱 후 **검증**을 빡세게 한다 — min ≥ max, 모르는 action, deposit인데 material 없음, 정의 안 된 재질 참조 등을 전부 명확한 한국어 메시지로 거부한다. "쓰레기가 들어오면 문 앞에서 막는다"는 원칙 (프론트에서 폼 validation과 같은 마인드).

## 6.7 process.yaml 완전 해부 — box 숫자 하나하나 읽기

### box란: 대각선 양 끝 두 점

`box: { min: [x, y, z], max: [x, y, z] }`는 직육면체를 **서로 대각선 반대편에 있는 두 꼭짓점**으로 정의한다. 방을 상상하면: `min`은 "바닥의 왼쪽-앞 모서리", `max`는 "천장의 오른쪽-뒤 모서리". 두 점만 있으면 방의 크기와 위치가 완전히 결정된다.

```
크기 계산:  가로 = max.x − min.x,  세로 = max.y − min.y,  높이 = max.z − min.z
규칙:      세 축 모두 min < max 여야 한다 (아니면 로더가 거부)
```

이 프로젝트의 축 의미 (YAML은 z-up):
- **x, y** = 웨이퍼(기판)를 위에서 내려다본 평면. 전체 무대는 0~100
- **z** = 높이. **쌓는 방향**. z=0이 맨 바닥

### 두 가지 핵심 패턴

**패턴 1 — "위에 딱 붙여 쌓기": 새 층의 min.z = 아래층의 max.z**

```yaml
Silicon:  z 0 → 20     # 기판. 두께 20
Oxide:    z 20 → 35    # min.z=20 = 실리콘의 max.z → 빈틈도 겹침도 없이 위에 안착
```

만약 Oxide를 z 15부터 시작하면? 실리콘(0~20)과 5만큼 겹치는데, deposit은 빈 공간만 채우므로 **겹친 부분은 무시되고 20~35만 생긴다**. 즉 조금 겹쳐도 안전하지만, 의도를 명확히 하려고 딱 맞춰 쓴다.

**패턴 2 — "판 곳을 그대로 채우기": etch와 deposit에 같은 box 사용**

```yaml
Trench Etch:  box { min: [30,30,10], max: [70,70,35] }   # 구멍 파기
Metal Fill:   box { min: [30,30,10], max: [70,70,35] }   # 같은 box!
```

deposit은 빈 공간만 채우니, 같은 box를 주면 **방금 판 구멍만 정확히 채워진다**. 구멍 밖은 기존 재료가 차지하고 있어 자동으로 무시된다. 이 두 패턴이 이 파일의 숫자 대부분을 설명한다.

### 아홉 스텝의 숫자를 전부 해석하면

단면도(중앙 y=50에서 자른 옆모습, 숫자는 z):

```
z=45                    ┌────── Top Metal Line ──────┐            x 20~80
z=40  ┌─────────────────┤                            ├─────────┐
      │   Oxide Cap     │ ┌── Via Metal (x 40~60) ─┐ │  Cap    │
z=33  ├─────────────────┴─┴────────────────────────┴─┴─────────┤ ← CMP 평탄면
      │     Oxide       │                            │  Oxide  │
z=20  ├─────────────────┤    Metal (Trench Fill)     ├─────────┤
      │    Silicon      │         x 30~70            │ Silicon │
z=10  │                 └────────────────────────────┘         │
z=0   └────────────────────────────────────────────────────────┘
      x=0              x=30                        x=70      x=100
```

| # | 스텝 | box | 숫자의 이유 |
|---|---|---|---|
| 1 | Silicon Substrate | [0,0,0]→[100,100,20] | 무대 전체(100×100)를 덮는 바닥. 두께 20 |
| 2 | Oxide Growth | [0,0,**20**]→[100,100,35] | min.z=20 = 기판 꼭대기 (패턴 1). 두께 15 |
| 3 | Trench Etch | [**30**,**30**,**10**]→[**70**,**70**,35] | x·y 30~70 = 중앙 정렬(중심 50 기준 ±20). min.z=10 < 20 → 산화막을 관통해 **실리콘을 10 깊이 파고듦**. max.z=35 = 표면까지 |
| 4 | Metal Fill | 3번과 동일 | 패턴 2 — 트렌치만 채움 |
| 5 | Metal CMP | [0,0,**33**]→[100,100,**36**] | 전면(0~100)에서 z=33 위를 싹 깎아 **평탄화**. max.z=36은 표면(35)보다 높기만 하면 됨 (여유값) |
| 6 | Oxide Cap | [0,0,**33**]→[100,100,40] | min.z=33 = CMP 후의 새 표면 (패턴 1). 두께 7 |
| 7 | Via Etch | [**40**,**40**,**33**]→[**60**,**60**,**40**] | 트렌치(30~70)보다 좁은 40~60 구멍, 역시 중심 50 대칭. z 33~40 = cap 두께 전체 → **바닥이 metal 윗면(33)에 닿는다** |
| 8 | Via Metal Fill | 7번과 동일 | 패턴 2 — via 구멍만 채움 |
| 9 | Top Metal Line | [**20**,45,**40**]→[**80**,**55**,45] | min.z=40 = cap 윗면 (패턴 1). x 20~80으로 길쭉하고 y 45~55로 좁은 **배선 모양** — via(40~60) 위를 가로질러 지나가며 전기적으로 연결되는 그림 |

읽는 요령 정리:
- **어디에(x·y)**: 중앙에 놓으려면 min과 max가 50 기준 대칭 (30~70, 40~60). 길쭉한 배선은 한 축만 넓게 (x 20~80, y 45~55)
- **어느 높이에(z)**: 쌓을 땐 아래층 꼭대기에서 시작. 팔 땐 min.z를 원하는 깊이까지 내리고, max.z는 표면 이상으로 여유 있게
- **etch의 max는 후하게 줘도 된다**: 어차피 재료가 있는 곳만 깎인다. CMP의 36, Trench의 35가 그 예

직접 확인해보기: process.yaml에서 Trench Etch의 min.z를 10 → 0으로 바꾸면? (기판을 바닥까지 관통한다.) Via Etch의 x를 40~60 → 10~30으로 옮기면? (via가 metal이 아닌 oxide 위에 뚫려 "연결이 끊긴" 회로가 된다 — 시각적으로 확인해보자.)

---

# 7장. 코드 전체 투어 — 클릭 한 번의 여정

## 7.1 파일 지도

```
pyqt-sample/
├── main.py              엔트리포인트 (조립: YAML 로드 → controller → QML)
├── process.yaml         공정 정의 (데이터)
├── core/                ★ 순수 로직 — Qt 없음, 테스트 가능
│   ├── model.py           AABB, Piece, Step, Action (자료구조)
│   ├── boolean_ops.py     subtract / deposit / etch
│   ├── yaml_loader.py     파싱 + 검증 + z-up→y-up 변환
│   ├── scene_builder.py   스텝 N개 적용 → 조각 목록, 재질별 그룹핑
│   └── mesh.py            면 수집 → 내부 면 제거 → 삼각형 → 바이너리
├── bridge/              ★ Python ↔ QML 다리
│   ├── geometry.py        ProcessGeometry (버퍼를 GPU 형식으로 주입)
│   ├── decor_geometry.py  그리드/축 라인 지오메트리
│   ├── step_model.py      StepListModel (ListView용 모델)
│   └── controller.py      ProcessController (모든 상태의 주인)
├── qml/                 ★ 뷰 (상태 없음)
│   ├── Main.qml           창 + 레이아웃 + 단축키
│   ├── StepPanel.qml      스텝 리스트 + 내비 버튼
│   ├── Viewport3D.qml     3D 씬 + 마우스 입력
│   └── OrbitCameraRig.qml 궤도 카메라
└── tests/               pytest 단위 테스트 30개
```

의존 방향이 한쪽으로만 흐른다: `qml → bridge → core`. core는 아무것도 모르고, qml은 아무것도 소유하지 않는다.

## 7.2 앱 시작 시퀀스 (main.py)

```
1. QGuiApplication 생성            ← Qt 앱의 이벤트 루프 (브라우저의 이벤트 루프에 해당)
2. load_process("process.yaml")    ← 파싱+검증. 실패하면 에러 문자열만 챙김
3. ProcessController(process)      ← 상태 소유자 탄생. 생성자에서 마지막 스텝까지
                                      씬을 계산해 지오메트리까지 채워 놓음
4. setContextProperty("controller", ...)  ← QML 전역 주입
5. engine.load("Main.qml")         ← UI 트리 생성, 바인딩 연결
6. app.exec()                      ← 이벤트 루프 시작 (여기서 멈춰서 계속 돎)
```

## 7.3 유저가 "Trench Etch"를 클릭하면

```
① StepPanel.qml: MouseArea.onClicked → controller.selectStep(2)   [QML → Python]
② controller._set_current(3)
③ build_scene(steps, 3)             core가 스텝 3개를 순서대로 적용
     deposit(실리콘) → deposit(산화막) → etch(트렌치)
     결과: 겹치지 않는 조각 목록 [(silicon, 박스×N), (oxide, 박스×M)]
④ group_by_material()               재질별로 묶음
⑤ build_mesh(조각들)                 재질마다: 면 수집 → 내부 면 상쇄 → 삼각형화
     → (vertex_bytes, index_bytes)
⑥ layer.geometry.set_mesh(...)      GPU 버퍼 교체 + update()
⑦ step_model.set_current(3)         dataChanged → 리스트의 뱃지/체크/하이라이트 갱신
⑧ currentStepChanged.emit()         "Step 3 / 9" 텍스트, ◀▶ 버튼 활성화 등 자동 재평가
⑨ 다음 프레임에 3D 뷰가 새 메시로 그려짐                     [Python → QML]
```

주목: ③~⑤는 **매번 처음부터 재계산**이다. 캐시가 없어서 코드가 단순한데, AABB 연산이 마이크로초 단위라 이 규모(스텝 수십 개)에선 전혀 문제없다. "일단 단순하게, 느려지면 그때 최적화"라는 실무 원칙의 예시.

## 7.4 테스트 이야기

[tests/](tests/)의 30개 테스트는 전부 **core만** 검사한다. 렌더링 없이 검증 가능한 이유가 바로 아키텍처 분리다. 특히 눈여겨볼 패턴:

- **성질 기반 테스트**: "부피 보존" 같은 수학적 성질을 다양한 입력에 대해 확인 — 개별 사례보다 훨씬 강력
- **와인딩 자동 검증**: 모든 삼각형의 외적과 저장된 법선의 내적이 양수인지 검사 — "면이 사라지는" 버그를 사람 눈 대신 수학으로 잡는다

실행: `.venv/bin/python -m pytest tests/ -v` (`-v`는 verbose, 테스트 이름까지 출력)

---

# 8장. 직접 해보기 — 연습문제

이해했는지 확인하는 최고의 방법. 쉬운 것부터.

**레벨 1 — 데이터만 (코드 수정 없음)**
1. [process.yaml](process.yaml)에서 트렌치를 더 깊게/넓게 바꿔 실행해보기
2. 산화막(oxide)의 `opacity`를 0.2로 바꿔보기 — 내부 면 제거의 효과가 더 잘 보인다
3. 새 재질 `nitride: { color: "#9c5fd4", opacity: 1.0 }`를 추가하고, 그 재질로 deposit 스텝을 하나 추가해보기
4. 일부러 min > max인 박스를 넣고 실행 → 에러 메시지가 어떻게 뜨는지 확인

**레벨 2 — QML (뷰 수정)**
5. [StepPanel.qml](qml/StepPanel.qml)에서 현재 스텝의 하이라이트 색을 바꿔보기
6. [Viewport3D.qml](qml/Viewport3D.qml)의 DirectionalLight 각도를 바꿔 그림자 방향 관찰하기
7. [OrbitCameraRig.qml](qml/OrbitCameraRig.qml)의 회전 감도(0.4)를 바꿔 조작감 비교하기

**레벨 3 — Python (로직 확장)**
8. REPL에서 직접 실험: `.venv/bin/python` 실행 후
   ```python
   from core.model import AABB
   from core.boolean_ops import subtract
   a = AABB((0,0,0), (10,10,10))
   b = AABB((4,4,4), (6,6,6))
   for piece in subtract(a, b): print(piece)   # 6조각이 나오나?
   ```
9. `Step`에 `description` 필드를 추가하고 YAML → 모델 → StepListModel role → delegate 툴팁까지 관통시켜보기 (전체 데이터 흐름을 한 번 왕복하는 최고의 연습)
10. (도전) 스텝 전환 시 새 조각이 위에서 내려오는 애니메이션 — QML의 `NumberAnimation` 조사부터

**레벨 4 — 개념 확인 질문** (답을 설명할 수 있으면 합격)
- 박스 하나가 왜 정점 8개가 아니라 24개인가?
- deposit 스텝이 기존 도형과 완전히 겹치면 무슨 일이 일어나는가?
- 내부 면 제거에서 왜 "면 쌍 삭제"가 아니라 2D 차집합이 필요한가?
- QML에서 `controller.currentStep`을 쓴 Text가 자동 갱신되는 메커니즘은? (키워드: Property, notify, Signal, emit)
- Ctrl+C를 눌렀을 때 traceback이 떴던 이유와 고친 방법은? ([main.py](main.py) 참고)

---

# 9장. 용어집

| 용어 | 한 줄 정의 |
|---|---|
| **AABB** | 축 정렬 박스. min/max 두 점으로 표현되는 기울지 않은 직육면체 |
| **alpha blending** | 반투명 픽셀을 뒤 배경색과 섞어 그리는 기법. 그리는 순서에 민감 |
| **back-face culling** | 카메라 반대편(뒷면) 삼각형을 그리지 않는 최적화 |
| **binding (바인딩)** | QML에서 프로퍼티에 표현식을 연결해, 의존 값 변경 시 자동 재평가되게 하는 것 |
| **bytes / QByteArray** | 바이너리 데이터 덩어리. JS의 ArrayBuffer에 해당 |
| **CCW (counter-clockwise)** | 반시계 방향. 앞면 판정의 기본 와인딩 |
| **context property** | Python 객체를 QML 전역 이름으로 주입하는 방법 |
| **dataclass** | 데이터 보관용 클래스를 자동 생성해주는 Python 데코레이터 |
| **delegate** | ListView가 항목 하나를 그릴 때 쓰는 템플릿 컴포넌트 |
| **deposit (증착)** | 재료를 쌓는 공정. 이 시뮬레이터에선 "빈 공간만 채움" |
| **DirectionalLight** | 태양광처럼 평행하게 쏟아지는 조명 |
| **etch (식각)** | 재료를 깎아내는 공정. 지정 영역의 모든 재질 제거 |
| **frozen** | dataclass 옵션. 생성 후 수정 불가(불변) |
| **index (인덱스)** | 정점 배열에서 삼각형을 구성할 번호. uint32, 삼각형당 3개 |
| **interpreter (인터프리터)** | 소스 코드를 즉시 실행하는 프로그램. python, node가 이것 |
| **mesh (메시)** | 정점+삼각형으로 이루어진 3D 형상 데이터 |
| **normal (법선)** | 표면이 향하는 방향의 단위 벡터. 조명 계산의 핵심 |
| **Node** | 3D 씬의 빈 오브젝트. 계층 구조로 변환(이동/회전)을 누적 |
| **orbit camera** | 타깃을 중심으로 궤도를 도는 카메라 (yaw/pitch/distance) |
| **pip** | Python 패키지 매니저 (npm에 해당) |
| **Property (Qt)** | Python 값을 QML에서 읽고 바인딩할 수 있게 노출하는 장치 |
| **PySide6** | Qt 6의 공식 Python 바인딩 |
| **QAbstractListModel** | ListView에 데이터를 공급하는 표준 모델 클래스 |
| **QML** | Qt의 선언형 UI 언어. 스크립트는 JavaScript |
| **QObject** | Qt 모든 클래스의 조상. 시그널/슬롯/프로퍼티의 기반 |
| **QQuick3DGeometry** | 커스텀 정점/인덱스 버퍼를 담아 GPU에 전달하는 클래스 |
| **rasterize** | 삼각형이 덮는 픽셀을 계산해 채우는 과정 |
| **REPL** | 한 줄씩 실행하는 대화형 창 (브라우저 콘솔에 해당) |
| **role** | 모델의 "열 이름". delegate의 required property와 연결됨 |
| **shell (셸)** | 터미널에서 명령을 해석하는 프로그램 (zsh, bash) |
| **Signal / Slot** | Qt의 이벤트 발신 / QML이 호출 가능한 메서드 |
| **stride** | 버퍼에서 정점 하나가 차지하는 바이트 수 (여기선 24) |
| **struct.pack** | Python 값들을 바이너리로 직렬화 (Float32Array 만들기에 해당) |
| **tuple** | 불변 고정 길이 값 묶음. 좌표 표현에 사용 |
| **uint32** | 부호 없는 32비트 정수 (0 ~ 약 42억) |
| **venv (가상환경)** | 프로젝트 전용 패키지 격리 공간 (node_modules에 해당) |
| **vertex (정점)** | 삼각형의 꼭짓점. 여기선 위치 3 + 법선 3 = float 6개 |
| **winding (와인딩)** | 삼각형 정점의 감기 방향. 앞/뒷면 판정 기준 |
| **YAML** | 사람이 읽기 편한 데이터 표기법 (JSON의 친척) |
| **y-up / z-up** | 어느 축을 "위"로 쓰는가 하는 좌표계 관례 |

---

## 추천 학습 순서 (4주 플랜)

- **1주차**: 0~2장. 터미널에서 venv 만들고 앱 실행까지 직접. REPL에서 Python 문법 실험. 연습문제 레벨 1.
- **2주차**: 3~4장. QML 파일들을 열어 바인딩/시그널 찾아보기. 연습문제 레벨 2. controller.py를 소리 내어 설명해보기.
- **3주차**: 5장. [mesh.py](core/mesh.py)와 [geometry.py](bridge/geometry.py)를 대조하며 읽기. "정점 24개" 질문에 답해보기.
- **4주차**: 6~7장. REPL에서 subtract 실험(레벨 3), 연습문제 9번 관통 과제, 레벨 4 질문 전부 답하기.

여기까지 소화하면 이 프로젝트를 "다 이해했다"고 말해도 된다. 막히는 부분이 있으면 해당 파일의 [교육 노트] 주석과 이 문서의 해당 장을 같이 읽자.
