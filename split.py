"""Build a standalone development database, leaving the original read-only."""
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

from phase1 import DATABASE, ROOT

DEVELOPMENT = ROOT / "data/development.duckdb"


def check_calendar(db):
    """Fail closed if a later release shortens the available follow-up."""
    test = db.execute("""
        SELECT count(*), min(score_month), max(disclosure_through)
        FROM calendar WHERE role = 'test'
    """).fetchone()
    cutoff = db.execute("SELECT max(score_month) FROM calendar").fetchone()[0]
    if test[0] != 12 or test[2] > cutoff:
        raise ValueError("Insufficient follow-up for the full 2024 test")
    last = db.execute("""
        SELECT max(disclosure_through) FROM calendar WHERE role = 'development'
    """).fetchone()[0]
    if last is None or last >= test[1]:
        raise ValueError("Development and test periods overlap")


def verify_copy(db):
    """Compare each copied month against its original row count."""
    for table, cutoff in [("snapshots", "202209"), ("events", "202309")]:
        differences = db.execute(f"""
            WITH expected AS (
                SELECT period, count(*) AS n FROM full_data.raw_perf
                WHERE period <= ? GROUP BY period
            ), copied AS (
                SELECT strftime(period, '%Y%m') AS period, count(*) AS n
                FROM {table} GROUP BY 1
            )
            SELECT count(*) FROM expected FULL JOIN copied USING (period)
            WHERE expected.n IS DISTINCT FROM copied.n
        """, [cutoff]).fetchone()[0]
        if differences:
            raise ValueError(f"{table} monthly counts disagree with the safe range")
    if db.execute("""
        SELECT count(*) FROM events WHERE exit_month > DATE '2023-09-01'
           OR (qualifying_exit AND exit_month IS NULL)
    """).fetchone()[0]:
        raise ValueError("Review effective dates before exposing development outcomes")


def publish(source=DATABASE, destination=DEVELOPMENT):
    if not source.is_file() or source.resolve() == destination.resolve():
        raise ValueError("Provide distinct source and development databases")
    with TemporaryDirectory(dir=destination.parent) as directory:
        pending = Path(directory) / "development.duckdb"
        with duckdb.connect(str(pending)) as db:
            db.execute("SET threads = 6")
            db.execute("SET memory_limit = '8GB'")
            path = source.as_posix().replace("'", "''")
            db.execute(f"ATTACH '{path}' AS full_data (READ_ONLY)")
            db.execute((ROOT / "split.sql").read_text(encoding="utf-8"))
            check_calendar(db)
            verify_copy(db)
        # Reopen independently to ensure the working file needs no attached source.
        with duckdb.connect(str(pending), read_only=True) as db:
            for query in [
                """SELECT role, min(score_month), max(score_month), count(*)
                   FROM calendar GROUP BY role ORDER BY 2""",
                "SELECT count(*) FROM snapshots",
                "SELECT count(*) FROM events",
                """SELECT count(*), countif(below_90), countif(balance_review)
                   FROM scoring_index""",
                """SELECT by_effective, count(*), count(DISTINCT loan_id),
                          count(actual_loss), sum(actual_loss)
                   FROM boundary_changes GROUP BY 1""",
            ]:
                print(query, db.execute(query).fetchall(), flush=True)
        pending.replace(destination)


if __name__ == "__main__":
    publish()
