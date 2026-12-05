from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QLineEdit,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

KINDS = [("survey", "Sondaggio"), ("bonus", "Bonus"), ("payout", "Riscatto")]


class EntryDialog(QDialog):
    def __init__(self, db, parent: QWidget | None = None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("Registra attività")
        self.setMinimumWidth(380)

        self.platform_box = QComboBox()
        self._platform_rows = db.platforms()
        for p in self._platform_rows:
            self.platform_box.addItem(p["name"], p["id"])

        self.kind_box = QComboBox()
        for value, label in KINDS:
            self.kind_box.addItem(label, value)

        self.title_edit = QLineEdit()
        self.euros_spin = QDoubleSpinBox()
        self.euros_spin.setRange(0.0, 10000.0)
        self.euros_spin.setDecimals(2)
        self.euros_spin.setSuffix(" €")
        self.euros_spin.setSingleStep(0.05)
        self.points_spin = QDoubleSpinBox()
        self.points_spin.setRange(0.0, 1000000.0)
        self.points_spin.setDecimals(0)
        self.points_spin.setSuffix(" pt")
        self.minutes_spin = QSpinBox()
        self.minutes_spin.setRange(0, 600)
        self.minutes_spin.setSuffix(" min")

        form = QFormLayout()
        form.addRow("Piattaforma", self.platform_box)
        form.addRow("Tipo", self.kind_box)
        form.addRow("Descrizione", self.title_edit)
        form.addRow("Importo", self.euros_spin)
        form.addRow("Punti", self.points_spin)
        form.addRow("Tempo impiegato", self.minutes_spin)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

        self.platform_box.currentIndexChanged.connect(self._sync_fields)
        self.kind_box.currentIndexChanged.connect(self._sync_fields)
        self._sync_fields()

    def _selected_platform(self):
        for p in self._platform_rows:
            if p["id"] == self.platform_box.currentData():
                return p
        return None

    def _sync_fields(self) -> None:
        platform = self._selected_platform()
        is_points = bool(platform and platform["currency"] == "points")
        self.euros_spin.setVisible(not is_points)
        self.points_spin.setVisible(is_points)
        is_payout = self.kind_box.currentData() == "payout"
        self.minutes_spin.setEnabled(not is_payout)
        if is_payout:
            self.minutes_spin.setValue(0)
        if is_points and self.kind_box.currentData() == "payout":
            self.euros_spin.setVisible(False)
            self.points_spin.setVisible(True)

    def accept(self) -> None:
        platform = self._selected_platform()
        kind = self.kind_box.currentData()
        is_points = platform["currency"] == "points"
        if kind == "payout":
            euros = 0.0 if is_points else self.euros_spin.value()
            points = self.points_spin.value() if is_points else 0.0
        else:
            euros = 0.0 if is_points else self.euros_spin.value()
            points = self.points_spin.value() if is_points else 0.0
        if euros <= 0 and points <= 0:
            self.title_edit.setFocus()
            return
        self.db.add_entry(
            platform_id=platform["id"],
            kind=kind,
            title=self.title_edit.text().strip(),
            euros=euros,
            points=points,
            minutes=0 if kind == "payout" else self.minutes_spin.value(),
        )
        super().accept()


class SettingsDialog(QDialog):
    def __init__(self, db, parent: QWidget | None = None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("Impostazioni")
        self.setMinimumWidth(380)

        self.goal_spin = QDoubleSpinBox()
        self.goal_spin.setRange(0.0, 1000.0)
        self.goal_spin.setDecimals(2)
        self.goal_spin.setSuffix(" €")
        self.goal_spin.setValue(float(db.get_setting("daily_goal_eur", "5.0")))

        self.rate_spins: dict[int, QDoubleSpinBox] = {}
        form = QFormLayout()
        form.addRow("Obiettivo giornaliero", self.goal_spin)
        for p in db.platforms():
            if p["currency"] != "points":
                continue
            spin = QDoubleSpinBox()
            spin.setRange(1.0, 100000.0)
            spin.setDecimals(1)
            spin.setSuffix(" pt = 1 €")
            spin.setValue(float(p["points_per_eur"]))
            self.rate_spins[p["id"]] = spin
            form.addRow(f"Tasso {p['name']}", spin)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def accept(self) -> None:
        self.db.set_setting("daily_goal_eur", str(self.goal_spin.value()))
        for platform_id, spin in self.rate_spins.items():
            self.db.set_points_per_eur(platform_id, spin.value())
        super().accept()


def format_eur(value: float) -> str:
    sign = "-" if value < 0 else ""
    return f"{sign}{abs(value):.2f} €"


def align_right() -> Qt.AlignmentFlag:
    return Qt.AlignRight | Qt.AlignVCenter
