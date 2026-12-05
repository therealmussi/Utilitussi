import os
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

APP_NAME = "SurveyPilot"

DEFAULT_PLATFORMS = [
    ("AttaPoll", "eur", 100.0),
    ("MultiPolls", "points", 100.0),
]


def default_db_path() -> Path:
    env = os.environ.get("SURVEYPILOT_DB")
    if env:
        path = Path(env)
        path.parent.mkdir(parents=True, exist_ok=True)
        return path
    if sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support" / APP_NAME
    else:
        base = Path.home() / ".local" / "share" / APP_NAME
    base.mkdir(parents=True, exist_ok=True)
    return base / "surveypilot.db"


class Database:
    def __init__(self, path: Path | None = None):
        self.path = Path(path) if path else default_db_path()
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self._migrate()
        self._seed()

    def _migrate(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS platforms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                currency TEXT NOT NULL CHECK (currency IN ('eur', 'points')),
                points_per_eur REAL NOT NULL DEFAULT 100.0,
                active INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform_id INTEGER NOT NULL REFERENCES platforms(id),
                kind TEXT NOT NULL CHECK (kind IN ('survey', 'bonus', 'payout')),
                title TEXT NOT NULL DEFAULT '',
                euros REAL NOT NULL DEFAULT 0,
                points REAL NOT NULL DEFAULT 0,
                minutes INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_entries_created ON entries(created_at);
            CREATE INDEX IF NOT EXISTS idx_entries_platform ON entries(platform_id);

            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )
        self.conn.commit()

    def _seed(self) -> None:
        for name, currency, rate in DEFAULT_PLATFORMS:
            self.conn.execute(
                "INSERT OR IGNORE INTO platforms (name, currency, points_per_eur) VALUES (?, ?, ?)",
                (name, currency, rate),
            )
        self.conn.execute(
            "INSERT OR IGNORE INTO settings (key, value) VALUES ('daily_goal_eur', '5.0')"
        )
        self.conn.commit()

    def platforms(self) -> list[sqlite3.Row]:
        return self.conn.execute(
            "SELECT * FROM platforms ORDER BY id"
        ).fetchall()

    def platform(self, platform_id: int) -> sqlite3.Row:
        return self.conn.execute(
            "SELECT * FROM platforms WHERE id = ?", (platform_id,)
        ).fetchone()

    def set_points_per_eur(self, platform_id: int, rate: float) -> None:
        self.conn.execute(
            "UPDATE platforms SET points_per_eur = ? WHERE id = ?",
            (rate, platform_id),
        )
        self.conn.commit()

    def add_entry(
        self,
        platform_id: int,
        kind: str,
        title: str,
        euros: float = 0.0,
        points: float = 0.0,
        minutes: int = 0,
        created_at: str | None = None,
    ) -> int:
        cur = self.conn.execute(
            """
            INSERT INTO entries (platform_id, kind, title, euros, points, minutes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                platform_id,
                kind,
                title,
                round(euros, 2),
                round(points, 2),
                int(minutes),
                created_at or datetime.now().isoformat(timespec="seconds"),
            ),
        )
        self.conn.commit()
        return cur.lastrowid

    def delete_entry(self, entry_id: int) -> None:
        self.conn.execute("DELETE FROM entries WHERE id = ?", (entry_id,))
        self.conn.commit()

    def recent_entries(self, limit: int = 10) -> list[sqlite3.Row]:
        return self.conn.execute(
            """
            SELECT e.*, p.name AS platform_name, p.currency
            FROM entries e JOIN platforms p ON p.id = e.platform_id
            ORDER BY e.created_at DESC, e.id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    def entries_between(self, start: str, end: str) -> list[sqlite3.Row]:
        return self.conn.execute(
            """
            SELECT e.*, p.name AS platform_name, p.currency, p.points_per_eur
            FROM entries e JOIN platforms p ON p.id = e.platform_id
            WHERE e.created_at >= ? AND e.created_at < ?
            ORDER BY e.created_at DESC
            """,
            (start, end),
        ).fetchall()

    def get_setting(self, key: str, default: str = "") -> str:
        row = self.conn.execute(
            "SELECT value FROM settings WHERE key = ?", (key,)
        ).fetchone()
        return row["value"] if row else default

    def set_setting(self, key: str, value: str) -> None:
        self.conn.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )
        self.conn.commit()
