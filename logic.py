"""Validation, business rules and learner classes for Learner Success Desk."""
import csv
from array import array
from datetime import date, timedelta

PASS_MARK = 60
FOLLOW_UP_DAYS = 14
SETTINGS = ("YYYY-MM-DD", 0, 100)  # date format, minimum mark, maximum mark
STANDARD_FEE = 500.00
FUNDED_FEE = 250.00


class Learner:
    """A standard learner; mark is protected by a validating property."""
    def __init__(self, learner_id, name, programme, quiz_mark, registered_on):
        self.learner_id = learner_id
        self.name = name
        self.programme = programme
        self._quiz_mark = None
        self.quiz_mark = quiz_mark
        self.registered_on = registered_on

    @property
    def quiz_mark(self):
        return self._quiz_mark

    @quiz_mark.setter
    def quiz_mark(self, value):
        if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 100:
            raise ValueError("Quiz mark must be a whole number from 0 to 100.")
        self._quiz_mark = value

    def calculate_fee(self):
        return STANDARD_FEE

    def outcome(self):
        return "PASS" if self.quiz_mark >= PASS_MARK else "AT RISK"

    def follow_up_date(self):
        return self.registered_on + timedelta(days=FOLLOW_UP_DAYS)


class FundedLearner(Learner):
    """Funded learner overrides the standard fee calculation."""
    def calculate_fee(self):
        return FUNDED_FEE


def normalise_and_validate(row):
    """Return a clean learner dictionary or raise ValueError with a clear reason."""
    required = ("learner_id", "name", "programme", "quiz_mark", "learner_type", "registered_on")
    clean = {key: str(row.get(key, "")).strip() for key in required}
    for key in required:
        if not clean[key]:
            raise ValueError(f"Missing value for {key}.")
    clean["learner_id"] = clean["learner_id"].upper()
    clean["name"] = " ".join(clean["name"].split())
    clean["programme"] = " ".join(clean["programme"].split()).title()
    clean["learner_type"] = clean["learner_type"].title()
    if clean["learner_type"] not in ("Standard", "Funded"):
        raise ValueError("Learner type must be Standard or Funded.")
    try:
        mark = int(clean["quiz_mark"])
    except ValueError:
        raise ValueError("Quiz mark must be a whole number, not text.")
    if not 0 <= mark <= 100:
        raise ValueError("Quiz mark must be between 0 and 100.")
    clean["quiz_mark"] = mark
    try:
        clean["registered_on"] = date.fromisoformat(clean["registered_on"])
    except ValueError:
        raise ValueError("Registration date must use YYYY-MM-DD.")
    return clean


def make_learner(record):
    """Factory demonstrates polymorphism through a shared calculate_fee method."""
    cls = FundedLearner if record["learner_type"] == "Funded" else Learner
    return cls(record["learner_id"], record["name"], record["programme"],
               record["quiz_mark"], record["registered_on"])


def calculate_results(records):
    """Calculate outcome, fee and follow-up date for accepted dictionaries."""
    results = []
    marks = array("i")
    for record in records:
        learner = make_learner(record)
        record = dict(record)
        record["outcome"] = learner.outcome()
        record["fee"] = learner.calculate_fee()
        record["follow_up"] = learner.follow_up_date()
        results.append(record)
        marks.append(learner.quiz_mark)
    return results, marks


def import_csv(path):
    accepted, rejected = [], []
    try:
        with open(path, "r", newline="", encoding="utf-8-sig") as csv_file:
            reader = csv.DictReader(csv_file)
            expected = {"learner_id", "name", "programme", "quiz_mark", "learner_type", "registered_on"}
            if not reader.fieldnames or not expected.issubset(set(reader.fieldnames)):
                raise ValueError("CSV headers do not match the required learner fields.")
            for line_number, row in enumerate(reader, start=2):
                try:
                    accepted.append(normalise_and_validate(row))
                except (ValueError, TypeError) as error:
                    rejected.append({"line": line_number, "learner_id": row.get("learner_id", "").strip(),
                                     "reason": str(error)})
    except FileNotFoundError:
        raise FileNotFoundError(f"CSV file not found: {path}")
    except OSError as error:
        raise OSError(f"Could not read CSV file: {error}")
    return accepted, rejected


def build_summary(records):
    passed = sum(r["outcome"] == "PASS" for r in records)
    at_risk = sum(r["outcome"] == "AT RISK" for r in records)
    programmes = {r["programme"] for r in records}
    total_fees = sum(r["fee"] for r in records)
    return {"accepted": len(records), "passed": passed, "at_risk": at_risk,
            "programmes": programmes, "total_fees": total_fees}
