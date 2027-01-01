"""Copy every table from the SQLite database to PostgreSQL (or any SQLAlchemy URL).

Usage (from the backend/ folder, app stopped):
    pip install "psycopg[binary]"
    python ../scripts/migrate_sqlite_to_postgres.py sqlite:///../data/autopost.db postgresql+psycopg://user:pass@host/autopost

Then set DATABASE_URL to the PostgreSQL URL and start the app. Tokens stay encrypted, so keep the
same APP_SECRET_KEY (or copy data/secret.key) on the new server.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from sqlalchemy import create_engine, func, select, text  # noqa: E402

from app import models  # noqa: E402,F401
from app.db import Base  # noqa: E402


def main(src_url: str, dst_url: str) -> None:
    src, dst = create_engine(src_url), create_engine(dst_url)
    Base.metadata.create_all(dst)
    with src.connect() as s, dst.begin() as d:
        for table in Base.metadata.sorted_tables:
            if d.execute(select(func.count()).select_from(table)).scalar():
                raise SystemExit(f"Target table {table.name} is not empty; aborting.")
            rows = [dict(r._mapping) for r in s.execute(select(table))]
            if rows:
                d.execute(table.insert(), rows)
            print(f"{table.name}: {len(rows)} rows")
        if dst.dialect.name == "postgresql":
            for table in Base.metadata.sorted_tables:
                pk = list(table.primary_key.columns)
                if len(pk) == 1 and pk[0].type.python_type is int:
                    d.execute(text(f"SELECT setval(pg_get_serial_sequence('{table.name}', '{pk[0].name}'), "
                                   f"COALESCE((SELECT MAX({pk[0].name}) FROM {table.name}), 1))"))
    print("Done.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
