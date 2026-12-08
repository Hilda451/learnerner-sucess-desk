import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3


#  DATABASE 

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


#  GUI CLASS 

class LearnerGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("Learner Progress Tracker")
        self.root.geometry("1100x650")

        self.create_widgets()
        self.refresh_records()

    #  WIDGETS

    def create_widgets(self):

        form_frame = ttk.LabelFrame(
            self.root,
            text="Learner Information"
        )

        form_frame.pack(fill="x", padx=10, pady=10)

        # Learner ID
        ttk.Label(form_frame,
                  text="Learner ID").grid(
                  row=0, column=0,
                  padx=5, pady=5)

        self.id_entry = ttk.Entry(form_frame)
        self.id_entry.grid(row=0, column=1)

        # Learner Name
        ttk.Label(form_frame,
                  text="Learner Name").grid(
                  row=0, column=2,
                  padx=5, pady=5)

        self.name_entry = ttk.Entry(form_frame)
        self.name_entry.grid(row=0, column=3)

        # Programme
        ttk.Label(form_frame,
                  text="Programme").grid(
                  row=1, column=0,
                  padx=5, pady=5)

        self.programme_combo = ttk.Combobox(
            form_frame,
            values=[
                "Python",
                "Cloud",
                "Data Science",
                "Cyber Security"
            ]
        )

        self.programme_combo.grid(
            row=1,
            column=1
        )

        # Quiz Mark
        ttk.Label(form_frame,
                  text="Quiz Mark").grid(
                  row=1, column=2,
                  padx=5, pady=5)

        self.mark_entry = ttk.Entry(form_frame)
        self.mark_entry.grid(row=1, column=3)

        # Learner Type
        ttk.Label(form_frame,
                  text="Learner Type").grid(
                  row=2, column=0,
                  padx=5, pady=5)

        self.type_combo = ttk.Combobox(
            form_frame,
            values=[
                "Funded",
                "Standard"
            ]
        )

        self.type_combo.grid(
            row=2,
            column=1
        )

        # Registration Date
        ttk.Label(form_frame,
                  text="Registration Date").grid(
                  row=2, column=2,
                  padx=5, pady=5)

        self.date_entry = ttk.Entry(form_frame)
        self.date_entry.grid(row=2, column=3)

        # Buttons
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=10)

        ttk.Button(
            button_frame,
            text="Add",
            command=self.add_record
        ).grid(row=0, column=0, padx=5)

        ttk.Button(
            button_frame,
            text="Find By ID",
            command=self.find_record
        ).grid(row=0, column=1, padx=5)

        ttk.Button(
            button_frame,
            text="Update Mark",
            command=self.update_record
        ).grid(row=0, column=2, padx=5)

        ttk.Button(
            button_frame,
            text="Delete",
            command=self.delete_record
        ).grid(row=0, column=3, padx=5)

        ttk.Button(
            button_frame,
            text="Refresh",
            command=self.refresh_records
        ).grid(row=0, column=4, padx=5)

        ttk.Button(
            button_frame,
            text="Summary",
            command=self.show_summary
        ).grid(row=0, column=5, padx=5)

        # Status Area
        self.status_label = ttk.Label(
            self.root,
            text="Ready",
            foreground="blue"
        )

        self.status_label.pack(pady=5)

        # Treeview
        columns = (
            "ID",
            "Name",
            "Programme",
            "Mark",
            "Type",
            "Date"
        )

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

    #  VALIDATION

    def validate_input(self):

        if not self.id_entry.get().strip():
            return False, "Learner ID is required."

        if not self.name_entry.get().strip():
            return False, "Learner name is required."

        if not self.programme_combo.get().strip():
            return False, "Select a programme."

        if not self.type_combo.get().strip():
            return False, "Select a learner type."

        try:
            mark = int(self.mark_entry.get())

            if mark < 0 or mark > 100:
                return False, "Mark must be between 0 and 100."

        except ValueError:
            return False, "Quiz mark must be numeric."

        return True, ""

    # ADD 

    def add_record(self):

        valid, message = self.validate_input()

        if not valid:
            self.status_label.config(
                text=message,
                foreground="red"
            )
            return

        try:
            conn = sqlite3.connect(
                "learner_progress.db"
            )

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

    # FIND 

    def find_record(self):

        learner_id = self.id_entry.get()

        conn = sqlite3.connect(
            "learner_progress.db"
        )

        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM learners
            WHERE learner_id = ?
        """, (learner_id,))

        result = cursor.fetchone()

        conn.close()

        if result:

            self.status_label.config(
                text=f"Learner Found: {result[1]}",
                foreground="green"
            )

        else:

            self.status_label.config(
                text="Learner not found.",
                foreground="red"
            )

    #  UPDATE 

    def update_record(self):

        try:
            learner_id = self.id_entry.get()
            new_mark = int(
                self.mark_entry.get()
            )

            conn = sqlite3.connect(
                "learner_progress.db"
            )

            cursor = conn.cursor()

            cursor.execute("""
                UPDATE learners
                SET quiz_mark = ?
                WHERE learner_id = ?
            """,
            (
                new_mark,
                learner_id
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
                text="Please enter a valid numeric mark.",
                foreground="red"
            )

    #  DELETE

    def delete_record(self):

        learner_id = self.id_entry.get()

        conn = sqlite3.connect(
            "learner_progress.db"
        )

        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM learners
            WHERE learner_id = ?
        """,
        (learner_id,))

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

    #  REFRESH 

    def refresh_records(self):

        for row in self.tree.get_children():
            self.tree.delete(row)

        conn = sqlite3.connect(
            "learner_progress.db"
        )

        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM learners"
        )

        rows = cursor.fetchall()

        conn.close()

        for row in rows:
            self.tree.insert(
                "",
                "end",
                values=row
            )

    #SUMMARY

    def show_summary(self):

        conn = sqlite3.connect(
            "learner_progress.db"
        )

        cursor = conn.cursor()

        cursor.execute("""
            SELECT COUNT(*),
                   AVG(quiz_mark)
            FROM learners
        """)

        total, average = cursor.fetchone()

        conn.close()

        if average is None:
            average = 0

        messagebox.showinfo(
            "Summary",
            f"Total Learners: {total}\n"
            f"Average Mark: {average:.2f}"
        )


#  MAIN PROGRAM 

create_database()

root = tk.Tk()

app = LearnerGUI(root)

root.mainloop()