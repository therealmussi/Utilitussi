import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["SURVEYPILOT_DB"] = os.path.join(
    tempfile.mkdtemp(prefix="surveypilot_test_"), "surveypilot.db"
)

APP_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_ROOT))

from PySide6.QtWidgets import QApplication

from surveypilot.db import Database
from surveypilot.stats import hourly_rate, platform_day_totals, platform_lifetime
from surveypilot.ui.main_window import MainWindow


def main() -> int:
    app = QApplication([])
    db = Database()
    platforms = {p["name"]: p for p in db.platforms()}
    assert set(platforms) == {"AttaPoll", "MultiPolls"}, platforms.keys()

    db.add_entry(platforms["AttaPoll"]["id"], "survey", "Sondaggio benessere", euros=1.20, minutes=8)
    db.add_entry(platforms["AttaPoll"]["id"], "bonus", "Bonus profilo", euros=0.30, minutes=2)
    db.add_entry(platforms["MultiPolls"]["id"], "survey", "Poll serale", points=120, minutes=4)
    payout_id = db.add_entry(platforms["AttaPoll"]["id"], "payout", "PayPal", euros=1.50)

    window = MainWindow(db)
    window.refresh()

    atta = platform_day_totals(db, platforms["AttaPoll"])
    multi = platform_day_totals(db, platforms["MultiPolls"])
    assert abs(atta["eur_equivalent"] - 1.50) < 1e-9, atta
    assert multi["points"] == 120, multi
    assert abs(multi["eur_equivalent"] - 1.20) < 1e-9, multi

    life = platform_lifetime(db, platforms["AttaPoll"])
    assert abs(life["balance_eur"] - 0.0) < 1e-9, life

    rate = hourly_rate(db)
    assert rate is not None and abs(rate - 2.7 / 14 * 60) < 1e-9, rate

    assert window.table.rowCount() == 4, window.table.rowCount()

    db.delete_entry(payout_id)
    life2 = platform_lifetime(db, platforms["AttaPoll"])
    assert abs(life2["balance_eur"] - 1.50) < 1e-9, life2

    print("SMOKE OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
