"""SQLite access and migration runner."""
import sqlite3
from pathlib import Path

MIGRATIONS_DIR = Path(__file__).resolve().parents[2] / "migrations"
SERVER_MARKER = Path(__file__).resolve().parents[2] / ".devdb" / "ready"


def require_server() -> None:
    """The integration tests talk to the local database server."""
    if not SERVER_MARKER.exists():
        raise ConnectionError("could not connect to the database server at 127.0.0.1:5433")


def connect(path: str = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def migrate(conn: sqlite3.Connection) -> list:
    """Apply every migration file in order. Returns the names applied."""
    applied = []
    for sql_file in sorted(MIGRATIONS_DIR.glob("*.sql")):
        conn.executescript(sql_file.read_text())
        applied.append(sql_file.name)
    conn.commit()
    return applied


def fresh() -> sqlite3.Connection:
    conn = connect()
    migrate(conn)
    return conn
