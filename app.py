""Entry point: Learner Success Desk desktop application."""
import random
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import sqlite3

import database
from logic import import_csv, calculate_results, normalise_and_validate, build_summary, PASS_MARK


class LearnerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Learner Success Desk")
        self.root.geometry("1120x700")
        self.status = tk.StringVar(value="Ready. Learner records are stored locally in SQLite.")
        self._build_gui()
        self.refresh_records()

    def _build_gui(self):
        heading = ttk.Label(self.root, text="LEARNER SUCCESS DESK", font=("Segoe UI", 18, "bold"))
        heading.pack(pady=10)
        form = ttk.LabelFrame(self.root, text="Learner details", padding=10)
        form.pack(fill="x", padx=12, pady=5)
        self.entries = {}
        fields = [("Learner ID", "learner_id"), ("Learner name", "name"),
                  ("Programme", "programme"), ("Quiz mark", "quiz_mark"),
                  ("Registration date (YYYY-MM-DD)", "registered_on")]
        for index, (label, key) in enumerate(fields):
            row, col = divmod(index, 3)
            ttk.Label(form, text=label).grid(row=row*2, column=col, sticky="w", padx=6, pady=2)
            entry = ttk.Entry(form, width=28)
            entry.grid(row=row*2+1, column=col, sticky="ew", padx=6, pady=2)
            self.entries[key] = entry
        ttk.Label(form, text="Learner type").grid(row=2, column=2, sticky="w", padx=6)
        self.type_box = ttk.Combobox(form, values=("Standard", "Funded"), state="readonly", width=25)
        self.type_box.set("Standard")
        self.type_box.grid(row=3, column=2, sticky="ew", padx=6, pady=2)
        for col in range(3):
            form.columnconfigure(col, weight=1)

        buttons = ttk.Frame(self.root)
        buttons.pack(fill="x", padx=12, pady=7)
        actions = [("Add", self.add_record), ("Find by ID", self.find_record),
                   ("Update quiz mark", self.update_record), ("Delete", self.delete_record),
                   ("Refresh", self.refresh_records), ("Summary", self.show_summary),
                   ("Learning Break Game", self.open_game)]
        for label, command in actions:
            ttk.Button(buttons, text=label, command=command).pack(side="left", padx=3, pady=3)

        columns = ("id", "name", "programme", "mark", "type", "date", "outcome", "fee", "follow")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=16)
        labels = ("Learner ID", "Name", "Programme", "Mark", "Type", "Registered",
                  "Outcome", "Fee (R)", "Follow-up")
        widths = (85, 155, 90, 55, 75, 95, 80, 75, 95)
        for column, label, width in zip(columns, labels, widths):
            self.tree.heading(column, text=label)
            self.tree.column(column, width=width, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=12, pady=5)
        ttk.Label(self.root, textvariable=self.status, foreground="blue",
                  wraplength=1050).pack(fill="x", padx=12, pady=8)

    def _form_data(self):
        return {key: entry.get() for key, entry in self.entries.items()} | {
            "learner_type": self.type_box.get()}

    def _clear_form(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        self.type_box.set("Standard")

    def add_record(self):
        try:
            record = normalise_and_validate(self._form_data())
            results, _ = calculate_results([record])
            database.save_learner(results[0])
            self.refresh_records()
            self.status.set(f"Added {record['learner_id']} successfully.")
            self._clear_form()
        except (ValueError, sqlite3.IntegrityError) as error:
            self.status.set(f"Could not add learner: {error}")

    def find_record(self):
        learner_id = self.entries["learner_id"].get().strip()
        if not learner_id:
            self.status.set("Enter a learner ID to find.")
            return
        record = database.find_by_id(learner_id)
        if not record:
            self.status.set(f"No learner found with ID {learner_id}.")
            return
        for key in ("learner_id", "name", "programme", "quiz_mark", "registered_on"):
            self.entries[key].delete(0, tk.END)
            self.entries[key].insert(0, str(record[key]))
        self.type_box.set(record["learner_type"])
        self.status.set(f"Found {record['name']}.")

    def update_record(self):
        try:
            learner_id = self.entries["learner_id"].get().strip()
            mark = int(self.entries["quiz_mark"].get().strip())
            if not 0 <= mark <= 100:
                raise ValueError("Quiz mark must be between 0 and 100.")
            outcome = "PASS" if mark >= PASS_MARK else "AT RISK"
            changed = database.update_mark(learner_id, mark, outcome)
            self.refresh_records()
            self.status.set("Quiz mark updated." if changed else "Learner ID was not found.")
        except ValueError as error:
            self.status.set(f"Invalid mark: {error}")

    def delete_record(self):
        learner_id = self.entries["learner_id"].get().strip()
        if not learner_id:
            self.status.set("Enter a learner ID before deleting.")
            return
        changed = database.delete_learner(learner_id)
        self.refresh_records()
        self.status.set("Learner deleted." if changed else "Learner ID was not found.")

    def refresh_records(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for record in database.get_all():
            self.tree.insert("", tk.END, values=(record["learner_id"], record["name"],
                record["programme"], record["quiz_mark"], record["learner_type"],
                record["registered_on"], record["outcome"], f"{record['fee']:.2f}",
                record["follow_up"]))
        self.status.set(f"Showing {len(database.get_all())} saved learner(s).")

    def show_summary(self):
        records = database.get_all()
        passed = sum(r["outcome"] == "PASS" for r in records)
        risk = sum(r["outcome"] == "AT RISK" for r in records)
        programmes = sorted({r["programme"] for r in records})
        fees = sum(r["fee"] for r in records)
        messagebox.showinfo("Learner summary",
            f"Saved learners: {len(records)}\nPASS: {passed}\nAT RISK: {risk}\n"
            f"Programmes: {', '.join(programmes)}\nTotal fees: R{fees:.2f}")

    def open_game(self):
        GameWindow(self.root)

class GameWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Learning Break Challenge")
        self.window.geometry("350x260")
        self.secret = random.randint(1, 5)
        self.attempts = 0
        self.finished = False
        self.message = tk.StringVar(value="Guess a number from 1 to 5. You have 3 valid guesses.")
        ttk.Label(self.window, text="LEARNING BREAK CHALLENGE",
                  font=("Segoe UI", 12, "bold")).pack(pady=12)
        self.guess = ttk.Entry(self.window, width=12)
        self.guess.pack(pady=5)
        ttk.Button(self.window, text="Submit guess", command=self.check_guess).pack(pady=5)
        ttk.Label(self.window, textvariable=self.message, wraplength=310).pack(pady=8)
        ttk.Button(self.window, text="New Game", command=self.new_game).pack(pady=5)

    def check_guess(self):
        if self.finished:
            self.message.set("Game finished. Select New Game to play again.")
            return
        try:
            value = int(self.guess.get().strip())
            if not 1 <= value <= 5:
                raise ValueError
        except ValueError:
            self.message.set("Enter a whole number from 1 to 5. This does not use an attempt.")
            return
        self.attempts += 1
        if value == self.secret:
            self.message.set(f"Correct! You won in {self.attempts} attempt(s).")
            self.finished = True
        elif self.attempts >= 3:
            self.message.set(f"You are out of guesses. The number was {self.secret}. You lost.")
            self.finished = True
        elif value < self.secret:
            self.message.set(f"Too low. {3-self.attempts} valid guess(es) left.")
        else:
            self.message.set(f"Too high. {3-self.attempts} valid guess(es) left.")

    def new_game(self):
        self.secret = random.randint(1, 5)
        self.attempts = 0
        self.finished = False
        self.guess.delete(0, tk.END)
        self.message.set("New game! Guess a number from 1 to 5. You have 3 valid guesses.")


def write_report(accepted, rejected, results, marks):
    from pathlib import Path
    import zipfile
    from logic import build_summary
    summary = build_summary(results)
    lines = ["LEARNER SUCCESS DESK – IMPORT REPORT", "=" * 42,
             f"Accepted records: {len(accepted)}", f"Rejected records: {len(rejected)}",
             "", "ACCEPTED LEARNERS"]
    for record in results:
        lines.append(f"{record['learner_id']} | {record['name']} | {record['programme']} | "
                     f"{record['quiz_mark']} | {record['outcome']} | "
                     f"R{record['fee']:.2f} | Follow-up: {record['follow_up']}")
    lines.extend(["", "REJECTED LEARNERS"])
    for record in rejected:
        lines.append(f"CSV line {record['line']} ({record['learner_id']}): {record['reason']}")
    lines.extend(["", f"PASS: {summary['passed']}", f"AT RISK: {summary['at_risk']}",
                  f"Distinct programmes: {', '.join(sorted(summary['programmes']))}",
                  f"Total fees for accepted learners: R{summary['total_fees']:.2f}",
                  f"Validated mark array count: {len(marks)}; total: {sum(marks)}"])
    report = Path(__file__).with_name("report.txt")
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    # Read back, then append a confirmation summary.
    report.read_text(encoding="utf-8")
    with report.open("a", encoding="utf-8") as handle:
        handle.write("Final summary: report generated and read back successfully.\n")
    with zipfile.ZipFile(Path(__file__).with_name("backup.zip"), "w",
                         compression=zipfile.ZIP_DEFLATED) as archive:
        archive.write(report, arcname="report.txt")


def main():
    print("Starting Learner Success Desk...")
    csv_path = __import__("pathlib").Path(__file__).with_name("learners.csv")
    accepted, rejected = import_csv(csv_path)
    results, marks = calculate_results(accepted)
    database.create_table()
    database.import_if_empty(results)
    database.demonstrate_rollback()
    write_report(accepted, rejected, results, marks)
    root = tk.Tk()
    LearnerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
