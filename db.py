"""One connection per operation. An explicit write transaction covers all checks and changes."""

import os
import sqlite3
from urllib.parse import urlsplit
from pathlib import Path
from contextlib import contextmanager
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")


def connect():
    url = os.getenv("TURSO_DATABASE_URL", "").strip()
    token = os.getenv("TURSO_AUTH_TOKEN", "").strip()
    if url or token or os.getenv("RENDER"):
        if not (url and token):
            raise RuntimeError(
                "Iestatiet gan TURSO_DATABASE_URL, gan TURSO_AUTH_TOKEN."
            )
        parsed = urlsplit(url)
        if (
            parsed.scheme not in {"libsql", "https"}
            or not parsed.hostname
            or parsed.username
            or parsed.password
            or parsed.query
            or parsed.fragment
        ):
            raise RuntimeError(
                "TURSO_DATABASE_URL jābūt datubāzes adresei bez marķiera."
            )
        import libsql

        return libsql.connect(database=url, auth_token=token, isolation_level=None)

    return sqlite3.connect(
        os.getenv("DB_PATH", ROOT / "serviss.db"), isolation_level=None, timeout=10
    )


@contextmanager
def database(write=False):
    conn = connect()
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
