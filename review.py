"""Validate exception coverage before publishing local review tables."""
import duckdb
from phase1 import DATABASE, ROOT


def review(db):
    db.execute("BEGIN")
    db.execute((ROOT / "review.sql").read_text(encoding="utf-8"))
    db.execute((ROOT / "timelines.sql").read_text(encoding="utf-8"))
    for table, measure in [("exit_review", "exit_date_review"),
                           ("gap_review", "gaps"), ("loss_reasons", "unknown_losses")]:
        actual = db.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        expected = db.execute(f"SELECT {measure} FROM quality").fetchone()[0]
        if actual != expected:
            db.execute("ROLLBACK")
            raise ValueError(f"{table} covers {actual} of {expected} flags")
    examples = db.execute("SELECT count(DISTINCT example) FROM example_timelines").fetchone()[0]
    if examples != 3:
        db.execute("ROLLBACK")
        raise ValueError("Expected all three early timeline examples")
    db.execute("COMMIT")


if __name__ == "__main__":
    with duckdb.connect(str(DATABASE)) as db:
        db.execute("SET threads=6")
        review(db)
        for query in [
            """SELECT exit_code, count(*) FROM exit_review GROUP BY 1""",
            """SELECT count(*) FROM exit_review WHERE exit_code IN ('02','03','09','15')""",
            """SELECT exit_code, month_shift, count(*),
               count(*) FILTER (WHERE period >= DATE '2025-10-01') AS since_change
               FROM exit_review GROUP BY 1,2 ORDER BY 1,2""",
            """SELECT count(DISTINCT loan_id), sum(missing_months), max(missing_months)
               FROM gap_review""",
            """SELECT reason, count(*), min(exit_month), max(exit_month)
               FROM loss_reasons GROUP BY 1""",
        ]:
            result = db.execute(query)
            print([field[0] for field in result.description], result.fetchall())
