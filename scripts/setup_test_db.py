"""Recreate the test database and apply every migration to it.

Reads TEST_DB_URL. The database is dropped first, so its name must end in
"_test" to protect real data.
"""
import os
from pathlib import Path

import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict

MIGRATIONS = Path(__file__).resolve().parent.parent / "migrations"


def main():
    url = os.getenv("TEST_DB_URL")
    if not url:
        raise SystemExit("TEST_DB_URL is not set. Run this through 'make test'.")

    name = conninfo_to_dict(url).get("dbname") or ""
    if not name.endswith("_test"):
        raise SystemExit(
            f"refusing to recreate database {name!r}: name must end in '_test'")

    with psycopg.connect(url, dbname="postgres", autocommit=True) as conn:
        db = sql.Identifier(name)
        conn.execute(sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(db))
        conn.execute(sql.SQL("CREATE DATABASE {}").format(db))

    with psycopg.connect(url) as conn:
        for path in sorted(MIGRATIONS.glob("*.sql")):
            conn.execute(path.read_text(encoding="utf-8"))
    print(f"{name} is ready")


if __name__ == "__main__":
    main()
