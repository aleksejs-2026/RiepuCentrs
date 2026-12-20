"""One connection per operation. An explicit write transaction covers all checks and changes."""

import os
import sqlite3
from pathlib import Path
from contextlib import contextmanager
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")


@contextmanager
def database(write=False):
    uri = os.getenv("SQLITECLOUD_URL")
    if uri:
        import sqlitecloud

        conn = sqlitecloud.connect(uri)
    elif os.getenv("RENDER"):
        raise RuntimeError("Render vidē obligāti jāiestata SQLITECLOUD_URL")
    else:
        conn = sqlite3.connect(
            os.getenv("DB_PATH", ROOT / "serviss.db"), isolation_level=None, timeout=10
        )
    try:
        conn.execute("PRAGMA foreign_keys=ON")
        if write:
            conn.execute("BEGIN IMMEDIATE")
        yield conn
        if write:
            # Explicit SQL lets the cloud driver propagate commit failures.
            conn.execute("COMMIT")
    except Exception:
        if write:
            conn.rollback()
        raise
    finally:
        conn.close()


def rows(c, sql, *params):
    cur = c.execute(sql, params)
    keys = [d[0] for d in cur.description]
    return [dict(zip(keys, row)) for row in cur.fetchall()]


def one(c, sql, *params):
    return next(iter(rows(c, sql, *params)), None)


def initialize():
    with database(True) as c:
        for stmt in (ROOT / "schema.sql").read_text(encoding="utf-8").split(";"):
            if stmt.strip():
                c.execute(stmt.strip())
