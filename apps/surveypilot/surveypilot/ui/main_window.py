from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QStatusBar,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from surveypilot import __version__
from surveypilot.notify import system_notify
from surveypilot.stats import (
    hourly_rate,
    last7_series,
    platform_day_totals,
    platform_lifetime,
)
from surveypilot.ui.dialogs import EntryDialog, SettingsDialog, align_right, format_eur

STYLE = """
QMainWindow, QDialog { background: #12141c; }
QLabel { color: #e7e9f0; }
QLabel[caption="true"] { color: #8b90a3; font-size: 11px; letter-spacing: 1px; }
QLabel[big="true"] { font-size: 34px; font-weight: 700; }
QLabel[title="true"] { font-size: 22px; font-weight: 700; }
QFrame[card="true"] {
    background: #1b1e2b;
    border: 1px solid #262a3b;
    border-radius: 12px;
}
QPushButton {
    background: #4f8cff; color: white; border: none;
    border-radius: 8px; padding: 8px 16px; font-weight: 600;
}
QPushButton:hover { background: #6a9dff; }
QPushButton[secondary="true"] { background: #262a3b; color: #c8ccdb; }
QPushButton[secondary="true"]:hover { background: #323755; }
QProgressBar {
    background: #262a3b; border: none; border-radius: 6px; height: 10px;
}
QProgressBar::chunk { background: #4f8cff; border-radius: 6px; }
QTableWidget {
    background: #1b1e2b; color: #e7e9f0; border: 1px solid #262a3b;
    border-radius: 10px; gridline-color: #262a3b;
}
QHeaderView::section {
    background: #1b1e2b; color: #8b90a3; border: none;
    padding: 6px; font-size: 11px;
}
QStatusBar { background: #12141c; color: #8b90a3; }
QComboBox, QSpinBox, QDoubleSpinBox, QLineEdit {
    background: #262a3b; color: #e7e9f0; border: 1px solid #323755;
    border-radius: 6px; padding: 6px;
}
"""


class Card(QFrame):
    def __init__(self):
        super().__init__()
        self.setProperty("card", True)
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(18, 16, 18, 16)
        self._layout.setSpacing(6)

    def layout(self) -> QVBoxLayout:
        return self._layout


def caption(text: str) -> QLabel:
    label = QLabel(text)
    label.setProperty("caption", True)
    return label


class MainWindow(QMainWindow):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setWindowTitle(f"SurveyPilot {__version__} · Mac · Local")
        self.resize(860, 720)
        self.setStyleSheet(STYLE)

        root = QWidget()
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(24, 20, 24, 16)
        root_layout.setSpacing(14)

        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.addWidget(self._title("SurveyPilot"))
        title_box.addWidget(caption("MAC · LOCAL · DATI SOLO SUL TUO MAC"))
        header.addLayout(title_box)
        header.addStretch(1)
        self.settings_btn = QPushButton("Impostazioni")
        self.settings_btn.setProperty("secondary", True)
        self.settings_btn.clicked.connect(self.open_settings)
        self.add_btn = QPushButton("＋ Registra attività")
        self.add_btn.clicked.connect(self.add_entry)
        header.addWidget(self.settings_btn)
        header.addWidget(self.add_btn)
        root_layout.addLayout(header)

        overview = caption("PANORAMICA GIORNALIERA")
        root_layout.addWidget(overview)

        cards = QHBoxLayout()
        cards.setSpacing(14)
        self.attapoll_card = Card()
        cards.addWidget(self.attapoll_card, 1)
        self.multipolls_card = Card()
        cards.addWidget(self.multipolls_card, 1)
        self.rate_card = Card()
        cards.addWidget(self.rate_card, 1)
        root_layout.addLayout(cards)

        self.goal_bar = QProgressBar()
        self.goal_bar.setTextVisible(False)
        self.goal_bar.setFixedHeight(10)
        self.goal_label = caption("")
        root_layout.addWidget(self.goal_bar)
        root_layout.addWidget(self.goal_label)

        platforms_caption = caption("PIATTAFORME")
        root_layout.addWidget(platforms_caption)
        self.platforms_box = QVBoxLayout()
        self.platforms_box.setSpacing(8)
        root_layout.addLayout(self.platforms_box)

        history_caption = caption("ULTIME ATTIVITÀ")
        root_layout.addWidget(history_caption)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["Quando", "Piattaforma", "Tipo", "Descrizione", "Valore"]
        )
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        header_view = self.table.horizontalHeader()
        header_view.setSectionResizeMode(3, QHeaderView.Stretch)
        root_layout.addWidget(self.table, 1)

        chart_caption = caption("ULTIMI 7 GIORNI")
        root_layout.addWidget(chart_caption)
        self.week_label = QLabel("")
        self.week_label.setWordWrap(True)
        root_layout.addWidget(self.week_label)

        self.setCentralWidget(root)
        status = QStatusBar()
        self.setStatusBar(status)
        self.status = status

        refresh_action = QAction(self)
        refresh_action.setShortcut("Ctrl+R")
        refresh_action.triggered.connect(self.refresh)
        self.addAction(refresh_action)

        self.refresh()

    def _title(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setProperty("title", True)
        return label

    def _big(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setProperty("big", True)
        return label

    def add_entry(self) -> None:
        dialog = EntryDialog(self.db, self)
        if dialog.exec():
            self.refresh()
            self.status.showMessage("Attività registrata", 4000)
            system_notify("SurveyPilot", "Attività registrata")

    def open_settings(self) -> None:
        dialog = SettingsDialog(self.db, self)
        if dialog.exec():
            self.refresh()

    def refresh(self) -> None:
        platforms = self.db.platforms()
        by_name = {p["name"]: p for p in platforms}

        self._fill_attapoll_card(by_name.get("AttaPoll"))
        self._fill_points_card(by_name.get("MultiPolls"))
        self._fill_rate_card()
        self._fill_goal()
        self._fill_platforms(platforms)
        self._fill_table()
        self._fill_week()

    def _fill_attapoll_card(self, platform) -> None:
        layout = self.attapoll_card.layout()
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        layout.addWidget(caption("ATTAPOLL OGGI"))
        if platform is None:
            layout.addWidget(self._big("—"))
            return
        totals = platform_day_totals(self.db, platform)
        layout.addWidget(self._big(format_eur(totals["eur_equivalent"])))
        goal = float(self.db.get_setting("daily_goal_eur", "5.0"))
        layout.addWidget(caption(f"Obiettivo: {goal:.2f} €"))
        layout.addWidget(caption(f"{totals['count']} attività · {totals['minutes']} min"))

    def _fill_points_card(self, platform) -> None:
        layout = self.multipolls_card.layout()
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        layout.addWidget(caption("MULTIPOLLS OGGI"))
        if platform is None:
            layout.addWidget(self._big("—"))
            return
        totals = platform_day_totals(self.db, platform)
        layout.addWidget(self._big(f"{totals['points']:.0f}"))
        layout.addWidget(caption("punti di oggi"))
        layout.addWidget(caption(f"≈ {format_eur(totals['eur_equivalent'])}"))

    def _fill_rate_card(self) -> None:
        layout = self.rate_card.layout()
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        layout.addWidget(caption("RENDIMENTO ORARIO"))
        rate = hourly_rate(self.db)
        layout.addWidget(self._big("—" if rate is None else f"{rate:.2f} €/h"))
        layout.addWidget(caption("media su tutte le piattaforme"))
        layout.addWidget(caption("tempo risparmiato: tracciamento automatico"))

    def _fill_goal(self) -> None:
        platforms = self.db.platforms()
        today_total = sum(
            platform_day_totals(self.db, p)["eur_equivalent"] for p in platforms
        )
        goal = float(self.db.get_setting("daily_goal_eur", "5.0"))
        percent = 0 if goal <= 0 else min(100, int(today_total / goal * 100))
        self.goal_bar.setValue(percent)
        self.goal_label.setText(
            f"Obiettivo giornaliero: {format_eur(today_total)} / {goal:.2f} € ({percent}%)"
        )

    def _fill_platforms(self, platforms) -> None:
        while self.platforms_box.count():
            item = self.platforms_box.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for p in platforms:
            row = QFrame()
            row.setProperty("card", True)
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(14, 10, 14, 10)
            name = QLabel(p["name"])
            name.setStyleSheet("font-weight: 600;")
            row_layout.addWidget(name)
            row_layout.addWidget(caption("Monitoraggio · manuale, nessuna automazione"))
            row_layout.addStretch(1)
            lifetime = platform_lifetime(self.db, p)
            balance = QLabel(f"Saldo: {format_eur(lifetime['balance_eur'])}")
            balance.setStyleSheet("font-weight: 600;")
            row_layout.addWidget(balance, alignment=align_right())
            self.platforms_box.addWidget(row)

    def _fill_table(self) -> None:
        rows = self.db.recent_entries(10)
        self.table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            kind_label = {
                "survey": "Sondaggio",
                "bonus": "Bonus",
                "payout": "Riscatto",
            }[r["kind"]]
            if r["currency"] == "points":
                value = f"{r['points']:.0f} pt" if r["points"] else "—"
            else:
                value = format_eur(r["euros"]) if r["euros"] else "—"
            if r["kind"] == "payout":
                value = "− " + value
            when = r["created_at"][:16].replace("T", " ")
            cells = [when, r["platform_name"], kind_label, r["title"] or "—", value]
            for j, text in enumerate(cells):
                item = QTableWidgetItem(text)
                if j in (0, 4):
                    item.setTextAlignment(align_right())
                self.table.setItem(i, j, item)

    def _fill_week(self) -> None:
        series = last7_series(self.db)
        max_value = max((v for _, v in series), default=0.0) or 1.0
        parts = []
        for label, value in series:
            bars = "▇" * max(1, int(round(value / max_value * 12))) if value > 0 else "·"
            parts.append(f"{label}  {bars}  {format_eur(value)}")
        self.week_label.setText("\n".join(parts))

    def closeEvent(self, event) -> None:
        reply = QMessageBox.question(
            self,
            "Chiudi SurveyPilot",
            "Chiudere SurveyPilot? Il monitoraggio in background arriverà nella v1.0.",
        )
        if reply == QMessageBox.Yes:
            event.accept()
        else:
            event.ignore()
