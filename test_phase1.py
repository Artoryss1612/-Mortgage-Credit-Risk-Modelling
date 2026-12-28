"""Temporary test cases only. These are not Freddie Mac observations."""
import json
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import duckdb
from phase1 import import_year


def row(width, values):
    return "|".join(values.get(i, "") for i in range(1, width + 1)) + "\n"


class ImportChecks(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source = Path(folder.name) / "historical_data_2015.zip"
        self.db = self.source.with_suffix(".duckdb")
        self.loan = row(31, {2: "202001", 11: "200000", 20: "A001"})
        self.month = row(35, {1: "A001", 2: "202001", 3: "199500", 4: "00"})

    def run_import(self, loans, months, quarters=4):
        with ZipFile(self.source, "w") as archive:
            for q in range(1, quarters + 1):
                buffer = BytesIO()
                with ZipFile(buffer, "w") as nested:
                    loan = loans if q == 1 else self.loan.replace("A001", f"B00{q}")
                    month = months if q == 1 else self.month.replace("A001", f"B00{q}")
                    nested.writestr(f"orig_2015Q{q}.txt", loan)
                    nested.writestr(f"perf_2015Q{q}.txt", month)
                archive.writestr(f"historical_data_2015Q{q}.zip", buffer.getvalue())
        return import_year(self.source, self.db)["checks"]

    def test_quarter_coverage(self):
        with self.assertRaisesRegex(ValueError, "2015Q4"):
            self.run_import(self.loan, self.month, quarters=3)
        with self.assertRaisesRegex(ValueError, "keys"):
            self.run_import(self.loan.replace("A001", "B002"), self.month)
        with self.assertRaisesRegex(ValueError, "keys"):
            self.run_import(self.loan, self.month.replace("A001", "B002"))

    def test_left_join_gap_and_unknown_loss(self):
        later = row(35, {1: "A001", 2: "202003", 4: "03", 9: "02"})
        orphan = self.month.replace("A001", "A004")
        result = self.run_import(self.loan, later + orphan + self.month)
        for key in ["gaps", "unmatched_rows", "unknown_losses"]:
            self.assertEqual(result[key], 1)
        self.assertEqual(result["joined_rows"], 6)
        self.assertEqual(json.loads(self.db.with_suffix(".json").read_text())["checks"], result)
        with duckdb.connect(str(self.db), read_only=True) as db:
            self.assertEqual(db.execute("SELECT min(status) FROM history").fetchone(), ("00",))

    def test_signed_recoveries_and_gain(self):
        sale = row(35, {1: "A001", 2: "202003", 9: "09", 10: "202003",
                        14: "-1", 15: "-10", 16: "-2", 17: "1", 22: "-1",
                        27: "10", 28: "1"})
        self.assertEqual(self.run_import(self.loan, sale)["matched_losses"], 1)
        self.assertEqual(self.run_import(self.loan, sale.replace("|-10|", "|-9|"))["differing_losses"], 1)

    def test_failed_refresh_preserves_previous_database(self):
        self.run_import(self.loan, self.month)
        for loans, months, reason in [
            (self.loan * 2, self.month, "keys"),
            (self.loan, self.month * 2, "keys"),
            (self.loan, self.month.replace("202001", "202013"), "keys"),
            (self.loan, self.month.replace("A001", ""), "keys"),
            (self.loan, "", "Empty"),
        ]:
            with self.assertRaisesRegex(ValueError, reason):
                self.run_import(loans, months)
        with duckdb.connect(str(self.db), read_only=True) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM history").fetchone(), (4,))

    def test_short_line(self):
        with self.assertRaises(duckdb.InvalidInputException):
            self.run_import(self.loan, self.month[:4])
