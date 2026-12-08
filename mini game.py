import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import random


# ==========================
# DATABASE SETUP
# ==========================

def create_database():
    conn = sqlite3.connect("learner_progress.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learners (
            learner_id TEXT PRIMARY KEY,
            learner_name TEXT NOT NULL,
            programme TEXT NOT NULL,
            quiz_mark INTEGER NOT NULL,
            learner_type TEXT NOT NULL,
            registration_date TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# TASK 5 - LEARNING BREAK GAME

class LearningBreakChallenge(tk.Toplevel):

    def __init__(self, parent):
        super().__init__(parent)

        self.title("Learning Break Challenge")
        self.geometry("400x300")
        self.resizable(False, False)

        ttk.Label(
            self,
            text="Guess the Secret Number (1 - 5)",
            font=("Arial", 12, "bold")
        ).pack(pady=10)

        self.info_label = ttk.Label(
            self,
            text="You have 3 valid attempts."
        )
        self.info_label.pack()

        self.guess_entry = ttk.Entry(self, width=15)
        self.guess_entry.pack(pady=10)

        self.guess_button = ttk.Button(
            self,
            text="Submit Guess",
            command=self.check_guess
        )
        self.guess_button.pack()

        self.feedback_label = ttk.Label(
            self,
            text="",
            foreground="blue"
        )
        self.feedback_label.pack(pady=15)

        ttk.Button(
            self,
            text="New Game",
            command=self.new_game
        ).pack(pady=10)

        self.new_game()

    def check_guess(self):

        if self.game_over:
            self.feedback_label.config(
                text="Game Over. Click New Game."
            )
            return

        guess_text = self.guess_entry.get().strip()

        try:
            guess = int(guess_text)
        except ValueError:
            self.feedback_label.config(
                text="Please enter a valid integer (1-5)."
            )
            return

        if guess < 1 or guess > 5:
            self.feedback_label.config(
                text="Guess must be between 1 and 5."
            )
            return

        self.attempts_left -= 1

        if guess == self.secret_number:

            self.feedback_label.config(
                text=f"Correct! You win! Number was {self.secret_number}"
            )

            self.guess_button.config(state="disabled")
            self.game_over = True
            return

        elif guess > self.secret_number:

            self.feedback_label.config(
                text=f"Too High! Attempts Left: {self.attempts_left}"
            )

        else:

            self.feedback_label.config(
                text=f"Too Low! Attempts Left: {self.attempts_left}"
            )

        if self.attempts_left == 0:

            self.feedback_label.config(
                text=f"You Lose! Number was {self.secret_number}"
            )

            self.guess_button.config(state="disabled")
            self.game_over = True

    def new_game(self):

        self.secret_number = random.randint(1, 5)
        self.attempts_left = 3
        self.game_over = False

        self.guess_entry.delete(0, tk.END)

        self.feedback_label.config(
            text="New Game Started. You have 3 attempts."
        )

        self.guess_button.config(state="normal")


# MAIN GUI

class LearnerGUI:

    def __init__(self, root):

        self.root = root
        self.root.title("Learner Progress Tracker")
        self.root.geometry("1100x650")

        self.create_widgets()
        self.refresh_records()

    def create_widgets(self):

        form_frame = ttk.LabelFrame(
            self.root,
            text="Learner Information"
        )

        form_frame.pack(fill="x", padx=10, pady=10)

        ttk.Label(form_frame, text="Learner ID").grid(row=0, column=0, padx=5, pady=5)
        self.id_entry = ttk.Entry(form_frame)
        self.id_entry.grid(row=0, column=1)

        ttk.Label(form_frame, text="Learner Name").grid(row=0, column=2, padx=5, pady=5)
        self.name_entry = ttk.Entry(form_frame)
        self.name_entry.grid(row=0, column=3)

        ttk.Label(form_frame, text="Programme").grid(row=1, column=0, padx=5, pady=5)

        self.programme_combo = ttk.Combobox(
            form_frame,
            values=["Python", "Cloud", "Data Science", "Cyber Security"]
        )
        self.programme_combo.grid(row=1, column=1)

        ttk.Label(form_frame, text="Quiz Mark").grid(row=1, column=2, padx=5, pady=5)
        self.mark_entry = ttk.Entry(form_frame)
        self.mark_entry.grid(row=1, column=3)

        ttk.Label(form_frame, text="Learner Type").grid(row=2, column=0, padx=5, pady=5)

        self.type_combo = ttk.Combobox(
            form_frame,
            values=["Funded", "Standard"]
        )
        self.type_combo.grid(row=2, column=1)

        ttk.Label(form_frame, text="Registration Date").grid(row=2, column=2, padx=5, pady=5)
        self.date_entry = ttk.Entry(form_frame)
        self.date_entry.grid(row=2, column=3)

        # Buttons
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=10)

        ttk.Button(button_frame, text="Add", command=self.add_record).grid(row=0, column=0, padx=5)
        ttk.Button(button_frame, text="Find By ID", command=self.find_record).grid(row=0, column=1, padx=5)
        ttk.Button(button_frame, text="Update Mark", command=self.update_record).grid(row=0, column=2, padx=5)
        ttk.Button(button_frame, text="Delete", command=self.delete_record).grid(row=0, column=3, padx=5)
        ttk.Button(button_frame, text="Refresh", command=self.refresh_records).grid(row=0, column=4, padx=5)
        ttk.Button(button_frame, text="Summary", command=self.show_summary).grid(row=0, column=5, padx=5)

        ttk.Button(
            button_frame,
            text="Learning Break Challenge",
            command=self.open_game
        ).grid(row=0, column=6, padx=5)

        self.status_label = ttk.Label(
            self.root,
            text="Ready",
            foreground="blue"
        )
        self.status_label.pack()

        columns = ("ID", "Name", "Programme", "Mark", "Type", "Date")

        self.tree = ttk.Treeview(
            self.root,
            columns=columns,
            show="headings"
        )

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=160)

        self.tree.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

    def validate_input(self):

        if not self.id_entry.get().strip():
            return False, "Learner ID is required."

        if not self.name_entry.get().strip():
            return False, "Learner Name is required."

        try:
            mark = int(self.mark_entry.get())

            if mark < 0 or mark > 100:
                return False, "Mark must be between 0 and 100."

        except ValueError:
            return False, "Quiz mark must be numeric."

        return True, ""

    def add_record(self):

        valid, message = self.validate_input()

        if not valid:
            self.status_label.config(text=message, foreground="red")
            return

        try:
            conn = sqlite3.connect("learner_progress.db")
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO learners
                VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                self.id_entry.get(),
                self.name_entry.get(),
                self.programme_combo.get(),
                int(self.mark_entry.get()),
                self.type_combo.get(),
                self.date_entry.get()
            ))

            conn.commit()
            conn.close()

            self.status_label.config(
                text="Record added successfully.",
                foreground="green"
            )

            self.refresh_records()

        except sqlite3.IntegrityError:
            self.status_label.config(
                text="Learner ID already exists.",
                foreground="red"
            )

    def find_record(self):

        conn = sqlite3.connect("learner_progress.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM learners WHERE learner_id = ?",
            (self.id_entry.get(),)
        )

        result = cursor.fetchone()

        conn.close()

        if result:
            self.status_label.config(
                text=f"Found Learner: {result[1]}",
                foreground="green"
            )
        else:
            self.status_label.config(
                text="Learner not found.",
                foreground="red"
            )

    def update_record(self):

        try:
            conn = sqlite3.connect("learner_progress.db")
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE learners
                SET quiz_mark = ?
                WHERE learner_id = ?
            """,
            (
                int(self.mark_entry.get()),
                self.id_entry.get()
            ))

            conn.commit()

            if cursor.rowcount > 0:
                self.status_label.config(
                    text="Quiz mark updated.",
                    foreground="green"
                )
            else:
                self.status_label.config(
                    text="Learner not found.",
                    foreground="red"
                )

            conn.close()
            self.refresh_records()

        except ValueError:
            self.status_label.config(
                text="Enter a valid mark.",
                foreground="red"
            )

    def delete_record(self):

        conn = sqlite3.connect("learner_progress.db")
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM learners WHERE learner_id = ?",
            (self.id_entry.get(),)
        )

        conn.commit()

        if cursor.rowcount > 0:
            self.status_label.config(
                text="Record deleted.",
                foreground="green"
            )
        else:
            self.status_label.config(
                text="Learner not found.",
                foreground="red"
            )

        conn.close()
        self.refresh_records()

    def refresh_records(self):

        for row in self.tree.get_children():
            self.tree.delete(row)

        conn = sqlite3.connect("learner_progress.db")
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM learners")
        rows = cursor.fetchall()

        conn.close()

        for row in rows:
            self.tree.insert("", "end", values=row)

    def show_summary(self):

        conn = sqlite3.connect("learner_progress.db")
        cursor = conn.cursor()

        cursor.execute("""
            SELECT COUNT(*), AVG(quiz_mark)
            FROM learners
        """)

        total, average = cursor.fetchone()

        conn.close()

        if average is None:
            average = 0

        messagebox.showinfo(
            "Summary",
            f"Total Learners: {total}\nAverage Mark: {average:.2f}"
        )

    def open_game(self):
        LearningBreakChallenge(self.root)


# RUN PROGRAM

create_database()

root = tk.Tk()
app = LearnerGUI(root)
root.mainloop()