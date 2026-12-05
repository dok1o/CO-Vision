"""Subscriptions in SQLite, shared by the Telegram bot and the web server."""
import json
import sqlite3
import time
from pathlib import Path

from notify import config

_SCHEMA = """
CREATE TABLE IF NOT EXISTS tg_subs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id INTEGER NOT NULL,
    district TEXT NOT NULL,
    device TEXT NOT NULL,
    lang TEXT NOT NULL DEFAULT 'en',
    label TEXT,
    created REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS push_subs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    endpoint TEXT NOT NULL UNIQUE,
    keys TEXT NOT NULL,
    district TEXT NOT NULL,
    device TEXT NOT NULL,
    lang TEXT NOT NULL DEFAULT 'en',
    label TEXT,
    created REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS tg_users (
    chat_id INTEGER PRIMARY KEY,
    lang TEXT NOT NULL DEFAULT 'en'
);
CREATE TABLE IF NOT EXISTS sent_log (
    channel TEXT NOT NULL,
    target TEXT NOT NULL,
    night TEXT NOT NULL,
    sent REAL NOT NULL,
    PRIMARY KEY (channel, target, night)
);
"""


class Store:
    def __init__(self, path=None):
        self.path = Path(path) if path else config.db_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._conn() as c:
            c.executescript(_SCHEMA)

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn

    def _run(self, sql: str, args=()) -> sqlite3.Cursor:
        conn = self._conn()
        try:
            with conn:
                return conn.execute(sql, args)
        finally:
            conn.close()

    def _rows(self, sql: str, args=()) -> list:
        conn = self._conn()
        try:
            return [dict(r) for r in conn.execute(sql, args).fetchall()]
        finally:
            conn.close()

    # Telegram users and subscriptions
    def set_lang(self, chat_id: int, lang: str) -> None:
        self._run(
            "INSERT INTO tg_users(chat_id, lang) VALUES(?, ?) "
            "ON CONFLICT(chat_id) DO UPDATE SET lang = excluded.lang",
            (chat_id, lang),
        )
        self._run("UPDATE tg_subs SET lang = ? WHERE chat_id = ?", (lang, chat_id))

    def get_lang(self, chat_id: int):
        rows = self._rows("SELECT lang FROM tg_users WHERE chat_id = ?", (chat_id,))
        return rows[0]["lang"] if rows else None

    def add_tg(self, chat_id: int, district: str, device: str, lang: str, label: str = None) -> int:
        cur = self._run(
            "INSERT INTO tg_subs(chat_id, district, device, lang, label, created) VALUES(?, ?, ?, ?, ?, ?)",
            (chat_id, district, device, lang, label, time.time()),
        )
        return cur.lastrowid

    def list_tg(self, chat_id: int = None) -> list:
        if chat_id is None:
            return self._rows("SELECT * FROM tg_subs ORDER BY id")
        return self._rows("SELECT * FROM tg_subs WHERE chat_id = ? ORDER BY id", (chat_id,))

    def remove_tg(self, chat_id: int, sub_id: int = None) -> int:
        if sub_id is None:
            return self._run("DELETE FROM tg_subs WHERE chat_id = ?", (chat_id,)).rowcount
        return self._run("DELETE FROM tg_subs WHERE chat_id = ? AND id = ?", (chat_id, sub_id)).rowcount

    # Browser push subscriptions
    def add_push(self, subscription: dict, district: str, device: str, lang: str, label: str = None) -> None:
        self._run(
            "INSERT INTO push_subs(endpoint, keys, district, device, lang, label, created) "
            "VALUES(?, ?, ?, ?, ?, ?, ?) ON CONFLICT(endpoint) DO UPDATE SET "
            "keys = excluded.keys, district = excluded.district, device = excluded.device, "
            "lang = excluded.lang, label = excluded.label",
            (subscription["endpoint"], json.dumps(subscription["keys"]), district, device, lang, label, time.time()),
        )

    def list_push(self) -> list:
        rows = self._rows("SELECT * FROM push_subs ORDER BY id")
        for r in rows:
            r["subscription"] = {"endpoint": r["endpoint"], "keys": json.loads(r["keys"])}
        return rows

    def get_push(self, endpoint: str):
        return next((r for r in self.list_push() if r["endpoint"] == endpoint), None)

    def remove_push(self, endpoint: str) -> int:
        return self._run("DELETE FROM push_subs WHERE endpoint = ?", (endpoint,)).rowcount

    # One scheduled alert per subscription per night
    def was_sent(self, channel: str, target, night: str) -> bool:
        return bool(self._rows(
            "SELECT 1 FROM sent_log WHERE channel = ? AND target = ? AND night = ?", (channel, str(target), night)
        ))

    def mark_sent(self, channel: str, target, night: str) -> None:
        self._run(
            "INSERT OR IGNORE INTO sent_log(channel, target, night, sent) VALUES(?, ?, ?, ?)",
            (channel, str(target), night, time.time()),
        )
