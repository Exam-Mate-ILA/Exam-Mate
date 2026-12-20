
import tkinter as tk
from tkinter import ttk, messagebox
import os

from database import connect_db


def open_pdf(file_path):
    """Open a PDF file using the default PDF application."""
    if not file_path or not os.path.exists(file_path):
        messagebox.showerror("File Not Found", "The PDF file could not be found.")
        return

    try:
        os.startfile(file_path)
    except Exception as error:
        messagebox.showerror("Error", f"Unable to open PDF:\n{error}")


def show_smart_search_page(root, student_name, on_back=None):

    # Clear the existing window
    for widget in root.winfo_children():
        widget.destroy()

    root.title("Exam-Mate - AI Smart Search")
    root.geometry("1100x700")
    root.configure(bg="#f4f6fb")

    # ---------------- DATABASE SEARCH ----------------

    def search_database():

        keyword = search_var.get().strip()
        semester = semester_var.get()

        for item in result_table.get_children():
            result_table.delete(item)

        results = []

        try:
            connection = connect_db()
            cursor = connection.cursor()

            # Search Question Papers
            cursor.execute("""
                SELECT
                    title,
                    subject,
                    semester,
                    exam_type,
                    exam_year,
                    file_path
                FROM question_papers
                WHERE
                    title LIKE ?
                    OR subject LIKE ?
                    OR exam_type LIKE ?
                    OR CAST(exam_year AS TEXT) LIKE ?
            """, (
                f"%{keyword}%",
                f"%{keyword}%",
                f"%{keyword}%",
                f"%{keyword}%"
            ))

            papers = cursor.fetchall()

            for paper in papers:
                title, subject, sem, exam_type, year, path = paper

                if semester != "All Semesters" and str(sem) != semester:
                    continue

                results.append((
                    "Question Paper",
                    title,
                    f"{subject} | Semester {sem} | {exam_type} | {year}",
                    path
                ))

            # Search Uploaded Study Materials
            cursor.execute("""
                SELECT
                    file_name,
                    student_name,
                    upload_date,
                    file_path
                FROM uploaded_files
                WHERE
                    file_name LIKE ?
                    OR student_name LIKE ?
            """, (
                f"%{keyword}%",
                f"%{keyword}%"
            ))

            files = cursor.fetchall()

            for file in files:
                file_name, uploaded_by, upload_date, path = file

                results.append((
                    "Study Material",
                    file_name,
                    f"Uploaded by {uploaded_by} | {upload_date}",
                    path
                ))

            connection.close()

            # Display Results
            for result in results:
                result_table.insert("", "end", values=result)

            result_count_label.config(
                text=f"{len(results)} result(s) found"
            )

            if not results:
                result_count_label.config(
                    text="No matching results found."
                )

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                f"Unable to search the database:\n{error}"
            )

    # ---------------- OPEN SELECTED FILE ----------------

    def open_selected_file(event=None):

        selected = result_table.selection()

        if not selected:
            messagebox.showwarning(
                "Select File",
                "Please select a file first."
            )
            return

        values = result_table.item(selected[0], "values")
        file_path = values[3]

        open_pdf(file_path)

    # ---------------- MAIN LAYOUT ----------------

    main_frame = tk.Frame(root, bg="#f4f6fb")
    main_frame.pack(fill="both", expand=True)

    # Header
    header = tk.Frame(main_frame, bg="#202b46", height=75)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(
        header,
        text="EXAM-MATE",
        font=("Arial", 20, "bold"),
        fg="white",
        bg="#202b46"
    ).pack(side="left", padx=25)

    tk.Label(
        header,
        text=f"Welcome, {student_name}",
        font=("Arial", 11),
        fg="white",
        bg="#202b46"
    ).pack(side="right", padx=25)

    # Content
    content = tk.Frame(main_frame, bg="#f4f6fb")
    content.pack(fill="both", expand=True, padx=35, pady=25)

    tk.Label(
        content,
        text="Smart Search",
        font=("Arial", 24, "bold"),
        bg="#f4f6fb",
        fg="#202b46"
    ).pack(anchor="w")

    tk.Label(
        content,
        text="Search question papers and uploaded study materials.",
        font=("Arial", 11),
        bg="#f4f6fb",
        fg="#666666"
    ).pack(anchor="w", pady=(5, 20))

    # Search Card
    search_card = tk.Frame(
        content,
        bg="white",
        padx=20,
        pady=20
    )
    search_card.pack(fill="x", pady=10)

    tk.Label(
        search_card,
        text="Enter a keyword",
        font=("Arial", 11, "bold"),
        bg="white"
    ).pack(anchor="w")

    search_var = tk.StringVar()

    search_entry = tk.Entry(
        search_card,
        textvariable=search_var,
        font=("Arial", 12),
        relief="solid",
        bd=1
    )
    search_entry.pack(fill="x", pady=10, ipady=7)

    search_entry.bind(
        "<Return>",
        lambda event: search_database()
    )

    # Semester Filter
    filter_frame = tk.Frame(search_card, bg="white")
    filter_frame.pack(fill="x", pady=5)

    tk.Label(
        filter_frame,
        text="Semester:",
        font=("Arial", 10),
        bg="white"
    ).pack(side="left", padx=(0, 10))

    semester_var = tk.StringVar(value="All Semesters")

    semester_combo = ttk.Combobox(
        filter_frame,
        textvariable=semester_var,
        values=["All Semesters", "1", "2", "3", "4", "5", "6", "7", "8"],
        state="readonly",
        width=18
    )
    semester_combo.pack(side="left")

    tk.Button(
        filter_frame,
        text="Search",
        command=search_database,
        bg="#3454d1",
        fg="white",
        font=("Arial", 10, "bold"),
        relief="flat",
        padx=25,
        pady=8,
        cursor="hand2"
    ).pack(side="left", padx=15)

    # Results Section
    results_frame = tk.Frame(content, bg="#f4f6fb")
    results_frame.pack(fill="both", expand=True, pady=15)

    tk.Label(
        results_frame,
        text="Search Results",
        font=("Arial", 16, "bold"),
        bg="#f4f6fb",
        fg="#202b46"
    ).pack(anchor="w", pady=5)

    result_count_label = tk.Label(
        results_frame,
        text="Enter a keyword and click Search.",
        font=("Arial", 10),
        bg="#f4f6fb",
        fg="#666666"
    )
    result_count_label.pack(anchor="w", pady=5)

    # Table
    table_frame = tk.Frame(results_frame)
    table_frame.pack(fill="both", expand=True)

    columns = ("type", "title", "details", "path")

    result_table = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings"
    )

    result_table.heading("type", text="Category")
    result_table.heading("title", text="File Name / Title")
    result_table.heading("details", text="Details")
    result_table.heading("path", text="File Path")

    result_table.column("type", width=140)
    result_table.column("title", width=230)
    result_table.column("details", width=350)
    result_table.column("path", width=250)

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=result_table.yview
    )

    result_table.configure(yscrollcommand=scrollbar.set)

    result_table.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    result_table.bind("<Double-1>", open_selected_file)

    # Buttons
    button_frame = tk.Frame(content, bg="#f4f6fb")
    button_frame.pack(fill="x", pady=10)

    tk.Button(
        button_frame,
        text="Open Selected PDF",
        command=open_selected_file,
        bg="#198754",
        fg="white",
        font=("Arial", 10, "bold"),
        relief="flat",
        padx=20,
        pady=9,
        cursor="hand2"
    ).pack(side="left")

    if on_back:
        tk.Button(
            button_frame,
            text="Back to Dashboard",
            command=on_back,
            bg="#6c757d",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=20,
            pady=9,
            cursor="hand2"
        ).pack(side="right")
