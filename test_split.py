"""Small, disposable calendar cases. No private records are required."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import duckdb

from split import publish


class CalendarTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source = Path(folder.name) / "source.duckdb"
        self.destination = Path(folder.name) / "development.duckdb"
        with duckdb.connect(str(self.source)) as db:
            db.execute("""
                CREATE TABLE quality AS SELECT '2021-01-01' AS earliest_month,
                                               '2026-06-01' AS latest_month;
                CREATE TABLE outcome_events (
                    loan_id VARCHAR, period DATE, status VARCHAR, exit_code VARCHAR,
                    exit_month DATE, actual_loss DECIMAL(18,2)
                );
                INSERT INTO outcome_events VALUES
                  ('a','2021-01-01','02',NULL,NULL,NULL),
                  ('a','2021-02-01','03',NULL,NULL,NULL),
                  ('a','2022-01-01','04','02','2022-02-01',-1),
                  ('b','2022-09-01','00',NULL,NULL,NULL),
                  ('b','2022-10-01','00',NULL,NULL,NULL),
                  ('b','2023-09-01','XX',NULL,NULL,NULL),
                  ('b','2023-10-01','00',NULL,NULL,NULL),
                  ('b','2024-01-01','00',NULL,NULL,NULL);
                CREATE VIEW raw_perf AS
                    SELECT strftime(period, '%Y%m') AS period FROM outcome_events;
                CREATE VIEW snapshot_fields AS
                    SELECT loan_id, period, status, 100 AS current_upb,
                           100 AS original_principal, DATE '2021-01-01' AS first_payment
                    FROM outcome_events;
            """)

    def test_boundaries_and_eligibility(self):
        publish(self.source, self.destination)
        with duckdb.connect(str(self.destination), read_only=True) as db:
            self.assertEqual(db.execute("""
                SELECT strftime(score_month, '%Y%m'), role FROM calendar
                WHERE score_month IN ('2022-09-01','2022-10-01','2023-12-01',
                                      '2024-01-01','2024-12-01','2025-01-01')
                ORDER BY score_month
            """).fetchall(), [('202209', 'development'), ('202210', 'buffer'),
                               ('202312', 'buffer'), ('202401', 'test'),
                               ('202412', 'test'), ('202501', 'later')])
            self.assertEqual(db.execute("""
                SELECT below_90 FROM scoring_index ORDER BY period
            """).fetchall(), [(True,), (False,), (True,)])
            self.assertEqual(db.execute("""
                SELECT by_report, by_effective FROM boundary_changes
            """).fetchall(), [(True, False)])
            self.assertEqual(db.execute("""
                SELECT serious_status FROM events WHERE status IN ('02','03','XX')
                ORDER BY period
            """).fetchall(), [(False,), (True,), (None,)])
            self.assertEqual(db.execute("SELECT count(*) FROM events").fetchone(), (6,))
            self.assertEqual(db.execute("SELECT count(*) FROM snapshots").fetchone(), (4,))

    def test_short_followup_preserves_existing_file(self):
        publish(self.source, self.destination)
        with duckdb.connect(str(self.source)) as db:
            db.execute("UPDATE quality SET latest_month = '2026-02-01'")
        with self.assertRaisesRegex(ValueError, "Insufficient"):
            publish(self.source, self.destination)
        with duckdb.connect(str(self.destination), read_only=True) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM snapshots").fetchone(), (4,))
