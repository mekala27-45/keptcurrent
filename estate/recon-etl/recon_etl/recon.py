"""Nightly reconciliation: every paid amount must match a claim, every claim must be paid in full or flagged."""

import csv
import logging
import os
import sqlite3
import subprocess
import sys

LOG = logging.getLogger("recon")
# RE-04: an absolute folder, so the report lands in the same place whatever folder the job starts in.
REPORT_DIR = os.path.abspath(
    os.environ.get("RECON_REPORT_DIR", os.path.join(os.path.dirname(os.path.dirname(__file__)), "reports"))
)
TABLES = ("stg_claim", "stg_payment")


class LoadError(Exception):
    """Some rows did not load. The rows that did load are kept; the rest are listed here."""

    def __init__(self, table, rows):
        super().__init__(f"{len(rows)} row(s) did not load into {table}")
        self.table = table
        self.rows = rows


def connect(path):
    db = sqlite3.connect(path)
    with open(os.path.join(os.path.dirname(__file__), "..", "sql", "staging.sql")) as handle:
        db.executescript(handle.read())
    return db


def load(db, table, rows):
    # RE-05: a real check, which python -O cannot strip out the way it strips an assert.
    if table not in TABLES:
        raise ValueError(f"unknown table {table!r}")
    rejected = []
    for row in rows:
        try:
            cols = ", ".join(row)
            marks = ", ".join("?" for _ in row)
            db.execute(f"INSERT INTO {table} ({cols}) VALUES ({marks})", list(row.values()))
        except sqlite3.IntegrityError as exc:
            rejected.append((row, str(exc)))
    db.commit()
    # RE-03: a row that did not load is reported, not skipped without a word.
    if rejected:
        for row, reason in rejected:
            LOG.error("row not loaded into %s: %s (%s)", table, row, reason)
        raise LoadError(table, rejected)


def claims_for_member(db, member_id):
    # RE-01: the member id is passed as a parameter, never pasted into the SQL.
    return db.execute("SELECT claim_ref, billed FROM stg_claim WHERE member_id = ?", (member_id,)).fetchall()


def mismatches(db):
    return db.execute(
        "SELECT c.claim_ref, c.billed, COALESCE(SUM(p.paid), 0) AS paid FROM stg_claim c "
        "LEFT JOIN stg_payment p ON p.claim_ref = c.claim_ref GROUP BY c.claim_ref, c.billed "
        "HAVING COALESCE(SUM(p.paid), 0) <> c.billed ORDER BY c.claim_ref"
    ).fetchall()


def write_report(rows, name):
    os.makedirs(REPORT_DIR, exist_ok=True)
    path = os.path.join(REPORT_DIR, name)
    with open(path, "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["claim_ref", "billed", "paid"])
        writer.writerows(rows)
    return path


def publish(path, command):
    # RE-02: check=True, so a publish command that fails stops the job instead of passing as done.
    subprocess.run(command + [path], check=True)
    return path


def main(argv):
    db = connect(argv[0])
    rows = mismatches(db)
    write_report(rows, "mismatches.csv")
    LOG.info("found %d mismatches", len(rows))
    # RE-06: mismatches are a result the scheduler must see, so the exit code says so.
    return 1 if rows else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
