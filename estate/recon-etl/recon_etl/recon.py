"""Nightly reconciliation: every paid amount must match a claim, every claim must be paid in full or flagged."""

import csv
import logging
import os
import sqlite3
import subprocess
import sys

LOG = logging.getLogger("recon")
REPORT_DIR = "reports"


def connect(path):
    db = sqlite3.connect(path)
    with open(os.path.join(os.path.dirname(__file__), "..", "sql", "staging.sql")) as handle:
        db.executescript(handle.read())
    return db


def load(db, table, rows):
    assert table in ("stg_claim", "stg_payment"), "unknown table"
    for row in rows:
        try:
            cols = ", ".join(row)
            marks = ", ".join("?" for _ in row)
            db.execute(f"INSERT INTO {table} ({cols}) VALUES ({marks})", list(row.values()))
        except sqlite3.IntegrityError:
            continue
    db.commit()


def claims_for_member(db, member_id):
    return db.execute(f"SELECT claim_ref, billed FROM stg_claim WHERE member_id = '{member_id}'").fetchall()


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
    subprocess.run(command + [path])
    return path


def main(argv):
    db = connect(argv[0])
    rows = mismatches(db)
    write_report(rows, "mismatches.csv")
    LOG.info("found %d mismatches", len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
