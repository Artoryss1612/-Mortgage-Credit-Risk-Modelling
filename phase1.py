"""Import the full 2015 Freddie Mac archive into a private, local DuckDB database."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile
import json

import duckdb

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "data/raw/historical_data_2015.zip"
DATABASE = ROOT / "data/mortgages_2015.duckdb"

# One-based positions in Freddie Mac's July 2026 header files.
LAYOUT = {
    "orig": (31, {2: "first_payment", 11: "original_principal", 20: "loan_id"}),
    "perf": (35, {
        1: "loan_id", 2: "period", 3: "current_upb", 4: "status",
        9: "exit_code", 10: "exit_month", 14: "insurance", 15: "sale_net",
        16: "other_recovery", 17: "expenses", 22: "actual_loss",
        27: "removal_upb", 28: "accrued_interest",
    }),
}



def unique_member(archive, name):
    matches = [item for item in archive.infolist() if Path(item.filename).name.lower() == name.lower()]
    if len(matches) != 1:
        raise ValueError(f"Expected one {name}, found {len(matches)}")
    return matches[0]


def load_file(db, archive, kind, folder, quarter):
    """Stream a single member to a private staging file and count physical lines."""
    width, fields = LAYOUT[kind]
    name = f"{kind}_2015Q{quarter}.txt"
    member = unique_member(archive, name)
    path = folder / name
    count = 0
    last = b""
    with archive.open(member) as source, path.open("wb") as staged:
        while block := source.read(4 * 1024 * 1024):
            count += block.count(b"\n")
            last = block[-1:]
            staged.write(block)
    if last and last != b"\n":
        count += 1
    if not count:
        raise ValueError(f"Empty file: {name}")

    # Strict parsing checks the full layout while retaining only selected columns.
    columns = {f"c{i}": "VARCHAR" for i in range(1, width + 1)}
    selection = ", ".join(f"nullif(trim(c{i}), '') AS {field}" for i, field in fields.items())
    statement = f"CREATE TABLE raw_{kind} AS" if quarter == 1 else f"INSERT INTO raw_{kind}"
    db.execute(f"""{statement} SELECT {quarter} AS source_quarter, {selection}
        FROM read_csv(?, columns={columns}, header=false, delim='|', quote='',
                      escape='', auto_detect=false, strict_mode=true)""", [str(path)])
    path.unlink()
    loaded = db.execute(f"SELECT count(*) FROM raw_{kind} WHERE source_quarter = ?", [quarter])
    if loaded.fetchone()[0] != count:
        raise ValueError(f"Row count changed while reading {name}")
    return {"member": member.filename, "rows": count, "crc32": f"{member.CRC:08x}"}


def load_year(db, archive, folder):
    report = {kind: {"rows": 0, "files": []} for kind in LAYOUT}
    for quarter in range(1, 5):
        member = unique_member(archive, f"historical_data_2015Q{quarter}.zip")
        with archive.open(member) as stream, ZipFile(stream) as nested:
            for kind in LAYOUT:
                details = load_file(db, nested, kind, folder, quarter)
                report[kind]["files"].append(details)
                report[kind]["rows"] += details["rows"]
                print(details, flush=True)
    return report


def validate_keys(db, kind):
    keys = "loan_id" if kind == "orig" else "loan_id, period"
    invalid = "loan_id IS NULL OR loan_id = 'LOAN IDENTIFIER'"
    if kind == "perf":
        invalid += " OR period IS NULL OR NOT regexp_full_match(period, '[0-9]{6}')"
        invalid += " OR try_strptime(period, '%Y%m') IS NULL"
    bad_keys = db.execute(f"""SELECT count(*) FROM (
        SELECT {keys} FROM raw_{kind} GROUP BY {keys}
        HAVING count(*) > 1 OR {invalid})""").fetchone()[0]
    if bad_keys:
        raise ValueError(f"{kind}: {bad_keys} invalid or repeated keys. Join stopped.")


def import_year(source=ARCHIVE, destination=DATABASE):
    if not source.is_file():
        raise FileNotFoundError(f"Save the full 2015 ZIP at {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as directory:
        folder = Path(directory)
        pending = folder / "import.duckdb"
        with ZipFile(source) as archive, duckdb.connect(str(pending)) as db:
            db.execute("SET threads = 6")
            db.execute("SET memory_limit = '10GB'")
            report = load_year(db, archive, folder)
            for kind in LAYOUT:
                validate_keys(db, kind)
            print("Annual keys verified. Checking timelines and losses.", flush=True)
            db.execute((ROOT / "checks.sql").read_text(encoding="utf-8"))
            result = db.execute("SELECT * FROM quality")
            checks = dict(zip([column[0] for column in result.description], result.fetchone()))
            report["checks"] = checks
            if checks["joined_rows"] != report["perf"]["rows"]:
                raise ValueError("Join changed the number of performance rows")
            db.execute("CREATE TABLE import_report AS SELECT ? AS report_json", [json.dumps(report)])
        # Replace the last successful import only after all checks finish.
        pending.replace(destination)
    destination.with_suffix(".json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    try:
        print(json.dumps(import_year(), indent=2))
    except (OSError, BadZipFile, ValueError, duckdb.Error) as error:
        raise SystemExit(f"Import stopped: {error}") from error
