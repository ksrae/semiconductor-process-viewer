"""스텝 리스트의 QAbstractListModel.

[교육 노트] 왜 QAbstractListModel인가?
QML ListView에 데이터를 주는 정석적인 방법. Python이 데이터를 소유하고
QML은 role 이름으로 읽기만 한다(뷰-데이터 분리). JS 배열로 넘기면 QML이
데이터 사본을 관리하게 되어 이 프로젝트의 원칙(데이터는 Python)에 어긋난다.
"""

from __future__ import annotations

from PySide6.QtCore import QAbstractListModel, QModelIndex, Qt

from core.model import Step


class StepListModel(QAbstractListModel):
    """공정 스텝 목록. current(현재 스텝 번호)에 따라 done/current role이 바뀐다."""

    NameRole = Qt.ItemDataRole.UserRole + 1
    ActionRole = Qt.ItemDataRole.UserRole + 2
    MaterialRole = Qt.ItemDataRole.UserRole + 3
    DoneRole = Qt.ItemDataRole.UserRole + 4
    CurrentRole = Qt.ItemDataRole.UserRole + 5

    def __init__(self, steps: list[Step], parent=None) -> None:
        super().__init__(parent)
        self._steps = steps
        self._current = 0  # 적용된 스텝 수 (0 = 빈 씬)

    # --- QAbstractListModel 구현 ---

    def rowCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self._steps)

    def roleNames(self):
        return {
            self.NameRole: b"name",
            self.ActionRole: b"action",
            self.MaterialRole: b"material",
            self.DoneRole: b"done",
            self.CurrentRole: b"isCurrent",
        }

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or not (0 <= index.row() < len(self._steps)):
            return None
        step = self._steps[index.row()]
        if role == self.NameRole:
            return step.name
        if role == self.ActionRole:
            return step.action.value
        if role == self.MaterialRole:
            return step.material or ""
        if role == self.DoneRole:
            # index.row() 스텝은 current가 (row+1) 이상일 때 이미 적용된 것
            return index.row() < self._current
        if role == self.CurrentRole:
            return index.row() == self._current - 1
        return None

    # --- 상태 갱신 (controller가 호출) ---

    def set_current(self, current: int) -> None:
        if current == self._current:
            return
        self._current = current
        if self._steps:
            self.dataChanged.emit(
                self.index(0),
                self.index(len(self._steps) - 1),
                [self.DoneRole, self.CurrentRole],
            )
