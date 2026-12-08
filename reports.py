"""reports.py - report.txt (write, read back, append) and backup.zip."""

import os
import sqlite3
import zipfile
from datetime import datetime

import database
import logic

REPORT_FILE = os.path.join(logic.BASE_DIR, "report.txt")
BACKUP_FILE = os.path.join(logic.BASE_DIR, "backup.zip")


def write_report(records, rejected):
    s = logic.summarise(records)
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("LEARNER RECORDS REPORT\n======================\n")
        f.write(f"Generated: {datetime.now():%Y-%m-%d %H:%M}\n\n")
        f.write(f"Valid records: {s['valid']}\n")
        f.write(f"Rejected records: {len(rejected)}\n\n")
        f.write("Valid learners:\n")
        for r in s["rows"]:
            f.write(f" {r['learner_id']} {r['name']} | {r['programme']} | "
                    f"{r['learner_type']} | mark {r['quiz_mark']} | {r['outcome']} | "
                    f"fee {logic.format_rand(r['fee'])} | follow-up {r['follow_up_date']}\n")
        f.write("\nRejected rows:\n")
        if not rejected:
            f.write(" (none)\n")
        for item in rejected:
            f.write(f" Line {item['line']}: {item['reason']}\n")
        f.write("\nSummary totals:\n")
        f.write(f" PASS: {s['pass_count']}\n")
        f.write(f" AT RISK: {s['at_risk_count']}\n")
        f.write(f" Distinct programmes: {len(s['programmes'])} "
                f"({', '.join(sorted(s['programmes']))})\n")
        f.write(f" Total fees: {logic.format_rand(s['total_fees'])}\n")


def confirm_report():
    """Read the report back to confirm it exists."""
    if not os.path.exists(REPORT_FILE):
        return False
    with open(REPORT_FILE, "r", encoding="utf-8") as f:
        text = f.read()
    print(f"report.txt confirmed: {len(text.splitlines())} lines")
    return True


def append_summary_line(records, rejected):
    with open(REPORT_FILE, "a", encoding="utf-8") as f:
        f.write(f"\nFinal summary: {len(records)} valid, {len(rejected)} rejected.\n")


def create_backup():
    """Zip the FINAL report (call after the summary line is appended)."""
    with zipfile.ZipFile(BACKUP_FILE, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(REPORT_FILE, arcname="report.txt")


def generate_all(rejected):
    """Build report from saved SQLite data, read back, append, zip.
    Returns (success, friendly_message)."""
    try:
        records = database.run(database.list_learners)
        write_report(records, rejected)
        if not confirm_report():
            return False, "report.txt could not be found after writing."
        append_summary_line(records, rejected)
        create_backup()
    except sqlite3.Error:
        return False, "Could not read the database to build the report."
    except (OSError, zipfile.BadZipFile) as err:
        return False, f"Could not write the report or backup: {err}"
    return True, "report.txt saved and backup.zip created."
```
