# learner sucess desk
# Application
Offline Python 3 desktop application for learner registration, quiz outcomes, follow-up dates, fees, SQLite record management and a number-guessing learning break game.

## Files
- `app.py` – entry point and Tkinter interface.
- `logic.py` – CSV validation, calculations, array, classes and business rules.
- `database.py` – SQLite create/read/insert/update/delete and rollback demonstration.
- `offline_api.py` – REST examples for inspection only; never imported by the GUI.
- `learners.csv` – original interpreted starter data.
- `learner.db` – generated local database.
- `report.txt` – generated import report.
- `backup.zip` – ZIP backup containing report.txt.

## Run in VS Code
1. Open this folder in VS Code.
2. Select a Python 3 interpreter.
3. Open the integrated terminal.
4. Run `python app.py`.
5. Tkinter, SQLite, CSV, datetime, array, random and zipfile use the Python standard library.
6. `offline_api.py` is source-only. It imports `requests` for visual assessment but is not executed by the application.

## Processing plan
CSV (`DictReader`) → trim and validate fields → reject bad rows with reasons → calculate PASS/AT RISK, fees and follow-up dates → create learner objects (FundedLearner overrides fee calculation) → store accepted records in SQLite → display records and summary in Tkinter → allow a number-guessing game.

## Business rules
- Quiz mark: whole number 0–100.
- PASS: mark >= 60; otherwise AT RISK.
- Standard fee: R500.00; Funded fee: R250.00.
- Follow-up date: registration date + 14 days.
- Registration date format: YYYY-MM-DD.
- Starter interpretation: L101 Amina Nkosi / Python / invalid mark / Standard; L102 Benjamin van Wyk / Data / 82 / Funded; L103 Carla Molefe / Python / 57 / Funded; L104 Dineo Sibiya / Cloud / 60 / Standard.

## Expected starter-data results
- Accepted: 3; rejected: 1.
- PASS: 2; AT RISK: 1.
- Distinct programmes: Cloud, Data, Python.
- Total fees: R1,000.00.
- L101 is rejected because `not-a-mark` is not a whole-number mark.

## Foreseeable errors and handling
1. A non-numeric or out-of-range quiz mark is rejected with a clear validation message.
2. A duplicate learner ID is rejected by the SQLite primary key and reported to the user.
3. A missing or incorrectly formatted CSV/date is reported rather than silently accepted.
4. A missing database or file access issue is handled by the relevant Python exception where applicable.

## Test record
The following are expected checks to perform on the assessment computer. Do not mark a manual GUI check as observed until you have run it there.

| Check | Expected result | Actual result |
|---|---|---|
| Import starter CSV | 3 accepted; 1 rejected | Pending local run |
| Valid calculation | 82 = PASS; 57 = AT RISK; 60 = PASS | Pending local run |
| Invalid import value | `not-a-mark` rejected with reason | Pending local run |
| Database insert/find/update/delete | Changes persist after Refresh/reopening | Pending local run |
| Game win | Correct guess wins and ends game | Pending local run |
| Game loss | Three incorrect valid guesses end game | Pending local run |
| Report and backup | report.txt generated and included in backup.zip | Pending local run |

## Git evidence
Initialise a local repository and make at least two meaningful commits:
```bash
git init
git add learners.csv logic.py database.py offline_api.py README.md
git commit -m "Create learner success desk project structure"
git add app.py
git commit -m "Add Tkinter learner management and learning game"
git log --oneline
```
Copy the output of `git log --oneline` into `git_log.txt`. No remote repository is required.

## Limitations / honest handover
- The supplied table formatting was ambiguous. The CSV uses the interpretation recorded above to match the stated expected totals.
- The GUI must be launched on a computer with a graphical desktop; a headless environment cannot display Tkinter.
- REST functions are intentionally not connected or called. `example.invalid` and the token are placeholders.
- The test table is a checklist until the user runs and observes each check locally.
