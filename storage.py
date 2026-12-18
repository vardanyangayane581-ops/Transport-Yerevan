import sqlite3
from contextlib import contextmanager

from config import DB_PATH

SUPPORTED_LANGS = ("hy", "ru", "en")


def init_db() -> None:
    with _connect() as con:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS user_lang (
                chat_id INTEGER PRIMARY KEY,
                lang    TEXT NOT NULL CHECK(lang IN ('hy','ru','en'))
            )
            """
        )


def get_lang(chat_id: int) -> str | None:
    with _connect() as con:
        row = con.execute(
            "SELECT lang FROM user_lang WHERE chat_id = ?", (chat_id,)
        ).fetchone()
    return row[0] if row else None


def set_lang(chat_id: int, lang: str) -> None:
    if lang not in SUPPORTED_LANGS:
        raise ValueError(f"unsupported lang: {lang}")
    with _connect() as con:
        con.execute(
            """
            INSERT INTO user_lang (chat_id, lang) VALUES (?, ?)
            ON CONFLICT(chat_id) DO UPDATE SET lang = excluded.lang
            """,
            (chat_id, lang),
        )


@contextmanager
def _connect():
    con = sqlite3.connect(DB_PATH)
    try:
        yield con
        con.commit()
    finally:
        con.close()
