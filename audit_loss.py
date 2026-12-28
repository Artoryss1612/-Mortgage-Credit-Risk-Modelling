"""Recover field 7 for missing exit losses from the exact source release."""
from zipfile import ZipFile
import json
import duckdb
from phase1 import ARCHIVE, DATABASE, unique_member


def scan_archive(db):
    # Use the exact raw keys. A later revision could change the missing amounts.
    report = json.loads(db.execute("SELECT report_json FROM import_report").fetchone()[0])
    missing = db.execute("""
        SELECT loan_id, period FROM raw_perf
        WHERE exit_code IN ('02','03','09','15') AND actual_loss IS NULL
    """).fetchall()
    targets = {(loan + "|" + month + "|").encode() for loan, month in missing}
    if not targets or any(len(key) != 20 for key in targets):
        raise ValueError("Check the missing-loss count and identifier format")
    rows = []
    with ZipFile(ARCHIVE) as annual:
        for q, info in enumerate(report["perf"]["files"], 1):
            nested = unique_member(annual, f"historical_data_2015Q{q}.zip")
            with annual.open(nested) as stream, ZipFile(stream) as files:
                member = unique_member(files, info["member"])
                if f"{member.CRC:08x}" != info["crc32"]:
                    raise ValueError("Archive differs from imported release")
                with files.open(member) as source:
                    for line in source:
                        if line[:20] in targets:
                            fields = line.split(b"|")
                            rows.append((fields[0].decode(), fields[1].decode(),
                                         fields[6].strip().decode() or None))
                print(f"Checked Q{q}", flush=True)
    if len(rows) != len(missing) or {(r[0], r[1]) for r in rows} != set(missing):
        raise ValueError("Missing-loss keys did not match the source exactly")
    return rows


if __name__ == "__main__":
    with duckdb.connect(str(DATABASE)) as db:
        rows = scan_archive(db)
        db.execute("BEGIN")
        db.execute("""CREATE OR REPLACE TABLE loss_review (
            loan_id VARCHAR, period VARCHAR, settlement_month VARCHAR,
            PRIMARY KEY(loan_id, period))""")
        db.executemany("INSERT INTO loss_review VALUES (?, ?, ?)", rows)
        db.execute("COMMIT")
        print(db.execute("""SELECT settlement_month IS NOT NULL, count(*)
                             FROM loss_review GROUP BY 1""").fetchall())
