import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import sqlite3
import os
import shutil
from datetime import datetime

DB_NAME = "exammate.db"
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER_DIR = os.path.join(BASE_DIR, "question_papers")
os.makedirs(PAPER_DIR, exist_ok=True)

BG = "#F4F6FA"
WHITE = "#FFFFFF"
PURPLE = "#6554C0"
TEXT = "#20243A"
MUTED = "#85899B"
BORDER = "#E8EAF1"


def connect_db():
    return sqlite3.connect(DB_NAME)


def setup_question_papers_table():
    with connect_db() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS question_papers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                department TEXT NOT NULL,
                semester TEXT NOT NULL,
                subject TEXT NOT NULL,
                exam_year TEXT NOT NULL,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                uploaded_by TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending',
                uploaded_at TEXT NOT NULL
            )
        """)


def show_question_papers_page(root, student_name, role="student", on_back=None):
    """Show the question-paper upload and library page."""
    setup_question_papers_table()

    for widget in root.winfo_children():
        widget.destroy()

    root.title("ExamMate - Question Papers")
    root.state("zoomed")
    root.configure(bg=BG)

    app = tk.Frame(root, bg=BG)
    app.pack(fill="both", expand=True)

    header = tk.Frame(app, bg=WHITE, height=65)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(header, text="▣  ExamMate", bg=WHITE, fg=PURPLE,
             font=("Segoe UI", 19, "bold")).pack(side="left", padx=24)
    tk.Label(header, text=f"Question Papers  /  {student_name}",
             bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).pack(side="right", padx=25)

    if on_back:
        tk.Button(
            header, text="← Back to Workspace", command=on_back,
            bg="#EEEAFE", fg=PURPLE, relief="flat", cursor="hand2",
            font=("Segoe UI", 9, "bold"), padx=12, pady=7
        ).pack(side="right", padx=8)

    content = tk.Frame(app, bg=BG)
    content.pack(fill="both", expand=True, padx=28, pady=20)

    tk.Label(content, text="Question Papers", bg=BG, fg=TEXT,
             font=("Segoe UI", 23, "bold")).pack(anchor="w")
    tk.Label(content,
             text="Browse previous-year papers or submit a paper for admin approval.",
             bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(4, 15))

    upload = tk.Frame(content, bg=WHITE, padx=16, pady=14,
                      highlightthickness=1, highlightbackground=BORDER)
    upload.pack(fill="x", pady=(0, 14))

    tk.Label(upload, text="Submit a Question Paper", bg=WHITE, fg=TEXT,
             font=("Segoe UI", 12, "bold")).pack(anchor="w")

    form = tk.Frame(upload, bg=WHITE)
    form.pack(fill="x", pady=(10, 5))

    fields = {}
    field_specs = [
        ("Paper title", "title"),
        ("Department", "department"),
        ("Semester (e.g. Semester 4)", "semester"),
        ("Subject", "subject"),
        ("Exam year", "year")
    ]

    for index, (label, key) in enumerate(field_specs):
        cell = tk.Frame(form, bg=WHITE)
        cell.grid(row=0, column=index, sticky="ew", padx=(0, 9))
        form.grid_columnconfigure(index, weight=1)
        tk.Label(cell, text=label, bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        entry = tk.Entry(cell, font=("Segoe UI", 9), relief="solid", bd=1)
        entry.pack(fill="x", pady=(5, 0), ipady=6)
        fields[key] = entry

    selected_file = {"path": ""}
    file_row = tk.Frame(upload, bg=WHITE)
    file_row.pack(fill="x", pady=(10, 0))

    file_label = tk.Label(file_row, text="No PDF selected", bg=WHITE,
                          fg=MUTED, font=("Segoe UI", 8))
    file_label.pack(side="left", padx=(0, 12))

    def browse_pdf():
        path = filedialog.askopenfilename(
            title="Select question paper PDF",
            filetypes=[("PDF files", "*.pdf")]
        )
        if path:
            selected_file["path"] = path
            file_label.config(text=os.path.basename(path), fg=PURPLE)

    tk.Button(file_row, text="Browse PDF", command=browse_pdf,
              bg="#EEEAFE", fg=PURPLE, relief="flat", cursor="hand2",
              font=("Segoe UI", 9, "bold"), padx=12, pady=7).pack(side="left")

    library = tk.Frame(content, bg=WHITE, padx=14, pady=13,
                       highlightthickness=1, highlightbackground=BORDER)
    library.pack(fill="both", expand=True)

    tk.Label(library, text="Question Paper Library", bg=WHITE, fg=TEXT,
             font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 10))

    filters = tk.Frame(library, bg=WHITE)
    filters.pack(fill="x", pady=(0, 10))

    dept_var = tk.StringVar(value="All")
    sem_var = tk.StringVar(value="All")
    year_var = tk.StringVar(value="All")
    status_var = tk.StringVar(value="All")

    def create_filter(label, variable, values):
        holder = tk.Frame(filters, bg=WHITE)
        holder.pack(side="left", padx=(0, 12))
        tk.Label(holder, text=label, bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        combo = ttk.Combobox(holder, textvariable=variable, values=values,
                             state="readonly", width=15)
        combo.pack(pady=(3, 0))
        combo.bind("<<ComboboxSelected>>", lambda event: refresh_list())
        return combo

    dept_combo = create_filter("Department", dept_var, ["All"])
    sem_combo = create_filter(
        "Semester", sem_var, ["All"] + [f"Semester {n}" for n in range(1, 7)]
    )
    year_combo = create_filter("Exam year", year_var, ["All"])
    if role.lower() == "admin":
        create_filter("Status", status_var, ["All", "Pending", "Approved", "Rejected"])

    columns = ("title", "department", "semester", "subject", "year", "status", "uploader")
    tree = ttk.Treeview(library, columns=columns, show="headings", height=9)
    specs = [
        ("title", "Paper title", 220),
        ("department", "Department", 100),
        ("semester", "Semester", 100),
        ("subject", "Subject", 150),
        ("year", "Year", 70),
        ("status", "Status", 90),
        ("uploader", "Uploaded by", 120)
    ]
    for key, heading, width in specs:
        tree.heading(key, text=heading)
        tree.column(key, width=width, anchor="w")
    tree.pack(fill="both", expand=True)

    selected_records = {}

    def refresh_list():
        for item in tree.get_children():
            tree.delete(item)
        selected_records.clear()

        with connect_db() as con:
            rows = con.execute("""
                SELECT id, title, department, semester, subject, exam_year,
                       status, uploaded_by, file_path
                FROM question_papers ORDER BY id DESC
            """).fetchall()

        departments = sorted({row[2] for row in rows})
        years = sorted({row[5] for row in rows}, reverse=True)
        dept_combo["values"] = ["All"] + departments
        year_combo["values"] = ["All"] + years

        for row in rows:
            paper_id, title, dept, sem, subject, year, status, uploader, path = row

            if dept_var.get() != "All" and dept != dept_var.get():
                continue
            if sem_var.get() != "All" and sem != sem_var.get():
                continue
            if year_var.get() != "All" and year != year_var.get():
                continue

            if role.lower() == "admin":
                if status_var.get() != "All" and status != status_var.get():
                    continue
            elif status != "Approved" and uploader != student_name:
                continue

            item = tree.insert("", "end", values=(
                title, dept, sem, subject, year, status, uploader
            ))
            selected_records[item] = (paper_id, path, status)

    def submit_paper():
        details = {key: entry.get().strip() for key, entry in fields.items()}
        if not all(details.values()):
            messagebox.showwarning("Missing details", "Please fill in all paper details.")
            return

        source = selected_file["path"]
        if not source or not os.path.isfile(source) or not source.lower().endswith(".pdf"):
            messagebox.showwarning("Select PDF", "Please browse and select a valid PDF.")
            return

        try:
            original_name = os.path.basename(source)
            unique_name = datetime.now().strftime("%Y%m%d_%H%M%S_%f_") + original_name
            destination = os.path.join(PAPER_DIR, unique_name)
            shutil.copy2(source, destination)

            with connect_db() as con:
                con.execute("""
                    INSERT INTO question_papers
                    (title, department, semester, subject, exam_year,
                     file_name, file_path, uploaded_by, status, uploaded_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Pending', ?)
                """, (
                    details["title"], details["department"], details["semester"],
                    details["subject"], details["year"], original_name, destination,
                    student_name, datetime.now().strftime("%d %b %Y, %I:%M %p")
                ))

            for entry in fields.values():
                entry.delete(0, tk.END)
            selected_file["path"] = ""
            file_label.config(text="No PDF selected", fg=MUTED)
            messagebox.showinfo(
                "Submitted",
                "Question paper submitted. It will appear for students after admin approval."
            )
            refresh_list()
        except (OSError, sqlite3.Error) as error:
            messagebox.showerror("Upload failed", str(error))

    tk.Button(file_row, text="Submit for Approval", command=submit_paper,
              bg=PURPLE, fg=WHITE, relief="flat", cursor="hand2",
              font=("Segoe UI", 9, "bold"), padx=14, pady=7).pack(side="right")

    def open_selected():
        chosen = tree.selection()
        if not chosen:
            messagebox.showwarning("Select paper", "Please select a paper first.")
            return
        _, path, status = selected_records[chosen[0]]
        if status != "Approved" and role.lower() != "admin":
            messagebox.showinfo("Pending approval", "This paper is waiting for admin approval.")
            return
        if not os.path.exists(path):
            messagebox.showerror("Missing file", "The saved PDF file cannot be found.")
            return
        try:
            os.startfile(path)
        except Exception as error:
            messagebox.showerror("Cannot open PDF", str(error))

    def update_status(new_status):
        chosen = tree.selection()
        if not chosen:
            messagebox.showwarning("Select paper", "Select a paper first.")
            return
        paper_id, _, _ = selected_records[chosen[0]]
        with connect_db() as con:
            con.execute("UPDATE question_papers SET status=? WHERE id=?",
                        (new_status, paper_id))
        refresh_list()
        messagebox.showinfo("Updated", f"Paper status changed to {new_status}.")

    actions = tk.Frame(library, bg=WHITE)
    actions.pack(fill="x", pady=(10, 0))

    tk.Button(actions, text="Open Selected PDF", command=open_selected,
              bg="#EEEAFE", fg=PURPLE, relief="flat", cursor="hand2",
              font=("Segoe UI", 9, "bold"), padx=12, pady=7).pack(side="left")

    if role.lower() == "admin":
        tk.Button(actions, text="Approve", command=lambda: update_status("Approved"),
                  bg="#E7F6ED", fg="#238A5B", relief="flat", cursor="hand2",
                  font=("Segoe UI", 9, "bold"), padx=12, pady=7).pack(side="left", padx=7)
        tk.Button(actions, text="Reject", command=lambda: update_status("Rejected"),
                  bg="#FCEBEC", fg="#C84650", relief="flat", cursor="hand2",
                  font=("Segoe UI", 9, "bold"), padx=12, pady=7).pack(side="left")

    refresh_list()
