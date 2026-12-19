import os

import psycopg
from dotenv import load_dotenv

load_dotenv()


def migrate():
    url = os.getenv("DATABASE_URL")
    if not url:
        raise SystemExit("DATABASE_URL is not set")

    with open("migrations/001_create_students.sql") as f:
        sql = f.read()

    with psycopg.connect(url) as conn:
        conn.execute(sql)
    print("Migration applied")


if __name__ == "__main__":
    migrate()
