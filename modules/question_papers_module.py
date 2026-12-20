
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import shutil
from datetime import datetime

from database import connect_db


# ==================================================
# CONFIGURATION
# ==================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

PAPER_DIR = os.path.join(
    BASE_DIR,
    "question_papers"
)

os.makedirs(PAPER_DIR, exist_ok=True)

BG = "#F4F2FA"
SIDEBAR = "#241B3A"
PRIMARY = "#7651D5"
WHITE = "#FFFFFF"
TEXT = "#282238"
MUTED = "#77718A"
RED = "#E85B68"

SEMESTERS = [
    "1", "2", "3", "4", "5", "6", "7", "8"
]

EXAM_TYPES = [
    "Model Exam",
    "Internal Exam",
    "Semester Exam",
    "University Exam",
    "Arrear Exam"
]


# ==================================================
# DATABASE SETUP
# ==================================================

def setup_question_papers_database():

    connection = connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS question_papers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                subject TEXT NOT NULL,
                semester TEXT NOT NULL,
                exam_type TEXT NOT NULL,
                exam_year TEXT NOT NULL,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                uploaded_by TEXT NOT NULL,
                uploader_role TEXT NOT NULL,
                upload_date TEXT NOT NULL
            )
        """)

        connection.commit()

    finally:
        connection.close()


# ==================================================
# MAIN QUESTION PAPER PAGE
# ==================================================

def show_question_papers_page(
    root,
    student_name,
    role="student",
    on_back=None
):

    setup_question_papers_database()

    is_admin = str(role).lower() == "admin"

    for widget in root.winfo_children():
        widget.destroy()

    root.title("Exam-Mate | Question Paper Library")
    root.geometry("1150x750")
    root.minsize(950, 650)
    root.configure(bg=BG)

    try:
        root.state("zoomed")
    except tk.TclError:
        pass

    # --------------------------------------------------
    # MAIN LAYOUT
    # --------------------------------------------------

    main = tk.Frame(root, bg=BG)
    main.pack(fill="both", expand=True)

    # --------------------------------------------------
    # SIDEBAR
    # --------------------------------------------------

    sidebar = tk.Frame(
        main,
        bg=SIDEBAR,
        width=235
    )

    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    tk.Label(
        sidebar,
        text="EXAM-MATE",
        font=("Arial", 22, "bold"),
        bg=SIDEBAR,
        fg=WHITE
    ).pack(pady=(30, 5))

    tk.Label(
        sidebar,
        text="QUESTION PAPER LIBRARY",
        font=("Arial", 8, "bold"),
        bg=SIDEBAR,
        fg="#B9A9E8"
    ).pack(pady=(0, 35))

    tk.Label(
        sidebar,
        text=f"Welcome, {student_name}",
        font=("Arial", 10, "bold"),
        bg=SIDEBAR,
        fg=WHITE,
        wraplength=190
    ).pack(pady=(0, 25), padx=10)

    # --------------------------------------------------
    # CONTENT
    # --------------------------------------------------

    content = tk.Frame(main, bg=BG)
    content.pack(side="right", fill="both", expand=True)

    header = tk.Frame(content, bg=BG)
    header.pack(fill="x", padx=30, pady=(25, 15))

    tk.Label(
        header,
        text="Question Paper Library",
        font=("Arial", 24, "bold"),
        bg=BG,
        fg=TEXT
    ).pack(anchor="w")

    tk.Label(
        header,
        text="Find and manage previous examination question papers.",
        font=("Arial", 10),
        bg=BG,
        fg=MUTED
    ).pack(anchor="w", pady=(5, 0))

    page = tk.Frame(content, bg=BG)
    page.pack(
        fill="both",
        expand=True,
        padx=30,
        pady=(5, 25)
    )

    # --------------------------------------------------
    # VARIABLES
    # --------------------------------------------------

    search_var = tk.StringVar()
    semester_var = tk.StringVar(value="All Semesters")
    subject_filter_var = tk.StringVar(value="All Subjects")
    type_filter_var = tk.StringVar(value="All Exam Types")

    # --------------------------------------------------
    # DATABASE FETCH
    # --------------------------------------------------

    def get_papers():

        connection = connect_db()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    id,
                    title,
                    subject,
                    semester,
                    exam_type,
                    exam_year,
                    file_name,
                    file_path,
                    uploaded_by,
                    uploader_role,
                    upload_date
                FROM question_papers
                ORDER BY id DESC
            """)

            return cursor.fetchall()

        finally:
            connection.close()

    # --------------------------------------------------
    # FILE OPEN
    # --------------------------------------------------

    def open_paper(file_path):

        if not os.path.isfile(file_path):

            messagebox.showerror(
                "File Not Found",
                "This question paper file is not available."
            )

            return

        try:
            os.startfile(file_path)

        except Exception as error:

            messagebox.showerror(
                "Open Error",
                f"Unable to open the PDF:\n{error}"
            )

    # --------------------------------------------------
    # FILE DOWNLOAD
    # --------------------------------------------------

    def download_paper(file_path, file_name):

        if not os.path.isfile(file_path):

            messagebox.showerror(
                "File Not Found",
                "The question paper file is missing."
            )

            return

        destination = filedialog.asksaveasfilename(
            title="Save Question Paper",
            initialfile=file_name,
            defaultextension=".pdf",
            filetypes=[
                ("PDF Files", "*.pdf")
            ]
        )

        if not destination:
            return

        try:

            shutil.copy2(file_path, destination)

            messagebox.showinfo(
                "Download Complete",
                "Question paper saved successfully."
            )

        except Exception as error:

            messagebox.showerror(
                "Download Error",
                str(error)
            )

    # --------------------------------------------------
    # DELETE PAPER
    # --------------------------------------------------

    def delete_paper(paper):

        paper_id = paper[0]
        file_path = paper[7]
        uploaded_by = paper[8]

        if not is_admin and uploaded_by != student_name:

            messagebox.showwarning(
                "Permission Denied",
                "You can delete only papers uploaded by you."
            )

            return

        confirm = messagebox.askyesno(
            "Delete Question Paper",
            "Are you sure you want to delete this paper?"
        )

        if not confirm:
            return

        connection = connect_db()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                DELETE FROM question_papers
                WHERE id = ?
            """, (paper_id,))

            connection.commit()

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

            return

        finally:
            connection.close()

        if os.path.exists(file_path):

            try:
                os.remove(file_path)
            except OSError as error:
                messagebox.showwarning(
                    "File Warning",
                    f"Database record deleted, but the PDF remains:\n{error}"
                )

        refresh_papers()

        messagebox.showinfo(
            "Deleted",
            "Question paper deleted successfully."
        )

    # --------------------------------------------------
    # UPLOAD PAPER WINDOW
    # --------------------------------------------------

    def upload_paper():

        upload_window = tk.Toplevel(root)
        upload_window.title("Upload Question Paper")
        upload_window.geometry("480x650")
        upload_window.configure(bg=WHITE)
        upload_window.resizable(False, False)
        upload_window.transient(root)
        upload_window.grab_set()

        tk.Label(
            upload_window,
            text="Upload Question Paper",
            font=("Arial", 19, "bold"),
            bg=WHITE,
            fg=TEXT
        ).pack(pady=(25, 5))

        tk.Label(
            upload_window,
            text="Enter paper details and select a PDF file.",
            font=("Arial", 9),
            bg=WHITE,
            fg=MUTED
        ).pack(pady=(0, 15))

        form = tk.Frame(
            upload_window,
            bg=WHITE,
            padx=30
        )

        form.pack(fill="both", expand=True)

        def make_label(text):

            tk.Label(
                form,
                text=text,
                font=("Arial", 10, "bold"),
                bg=WHITE,
                fg=TEXT
            ).pack(anchor="w", pady=(9, 4))

        def make_entry():

            entry = tk.Entry(
                form,
                font=("Arial", 10),
                relief="solid",
                bd=1
            )

            entry.pack(fill="x", ipady=7)

            return entry

        # Title

        make_label("Paper Title")
        title_entry = make_entry()

        # Subject

        make_label("Subject Name")
        subject_entry = make_entry()

        # Semester

        make_label("Semester")

        semester_box = ttk.Combobox(
            form,
            values=SEMESTERS,
            state="readonly",
            font=("Arial", 10)
        )

        semester_box.pack(fill="x", ipady=5)

        # Exam Type

        make_label("Exam Type")

        exam_box = ttk.Combobox(
            form,
            values=EXAM_TYPES,
            state="readonly",
            font=("Arial", 10)
        )

        exam_box.pack(fill="x", ipady=5)

        # Exam Year

        make_label("Exam Year")
        year_entry = make_entry()
        year_entry.insert(0, str(datetime.now().year))

        # PDF Selection

        make_label("Select PDF File")

        selected_file_var = tk.StringVar()

        def browse_pdf():

            selected = filedialog.askopenfilename(
                parent=upload_window,
                title="Select Question Paper PDF",
                filetypes=[
                    ("PDF Files", "*.pdf")
                ]
            )

            if selected:
                selected_file_var.set(selected)

        file_row = tk.Frame(form, bg=WHITE)
        file_row.pack(fill="x")

        tk.Entry(
            file_row,
            textvariable=selected_file_var,
            font=("Arial", 9),
            state="readonly"
        ).pack(
            side="left",
            fill="x",
            expand=True,
            ipady=7
        )

        tk.Button(
            file_row,
            text="Browse",
            bg="#EEE9FA",
            fg=PRIMARY,
            relief="flat",
            command=browse_pdf
        ).pack(side="right", padx=(5, 0), ipady=5)

        # Save Paper

        def save_paper():

            title = title_entry.get().strip()
            subject = subject_entry.get().strip()
            semester = semester_box.get().strip()
            exam_type = exam_box.get().strip()
            year = year_entry.get().strip()
            selected_file = selected_file_var.get().strip()

            if not all([
                title,
                subject,
                semester,
                exam_type,
                year,
                selected_file
            ]):

                messagebox.showwarning(
                    "Missing Information",
                    "Please complete all fields and select a PDF.",
                    parent=upload_window
                )

                return

            if not year.isdigit() or len(year) != 4:

                messagebox.showwarning(
                    "Invalid Year",
                    "Enter a valid four-digit year.",
                    parent=upload_window
                )

                return

            if not os.path.isfile(selected_file):

                messagebox.showerror(
                    "Invalid File",
                    "Selected file does not exist.",
                    parent=upload_window
                )

                return

            if not selected_file.lower().endswith(".pdf"):

                messagebox.showerror(
                    "Invalid File",
                    "Only PDF files are allowed.",
                    parent=upload_window
                )

                return

            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S_%f"
            )

            original_name = os.path.basename(selected_file)

            stored_name = f"{timestamp}_{original_name}"

            destination = os.path.join(
                PAPER_DIR,
                stored_name
            )

            try:

                shutil.copy2(
                    selected_file,
                    destination
                )

                connection = connect_db()

                try:
                    cursor = connection.cursor()

                    cursor.execute("""
                        INSERT INTO question_papers (
                            title,
                            subject,
                            semester,
                            exam_type,
                            exam_year,
                            file_name,
                            file_path,
                            uploaded_by,
                            uploader_role,
                            upload_date
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        title,
                        subject,
                        semester,
                        exam_type,
                        year,
                        original_name,
                        destination,
                        student_name,
                        role,
                        datetime.now().strftime(
                            "%d-%m-%Y %I:%M %p"
                        )
                    ))

                    connection.commit()

                finally:
                    connection.close()

                refresh_papers()
                upload_window.destroy()

                messagebox.showinfo(
                    "Upload Successful",
                    "Question paper added to the library."
                )

            except Exception as error:

                if os.path.exists(destination):
                    os.remove(destination)

                messagebox.showerror(
                    "Upload Failed",
                    str(error),
                    parent=upload_window
                )

        tk.Button(
            form,
            text="Save Question Paper",
            font=("Arial", 10, "bold"),
            bg=PRIMARY,
            fg=WHITE,
            relief="flat",
            cursor="hand2",
            command=save_paper
        ).pack(
            fill="x",
            pady=(22, 10),
            ipady=10
        )

        tk.Button(
            form,
            text="Cancel",
            font=("Arial", 10),
            bg="#EEEEEE",
            fg=TEXT,
            relief="flat",
            command=upload_window.destroy
        ).pack(fill="x", ipady=8)

    # --------------------------------------------------
    # FILTER AND SEARCH
    # --------------------------------------------------

    filter_card = tk.Frame(
        page,
        bg=WHITE,
        padx=18,
        pady=15
    )

    filter_card.pack(fill="x", pady=(0, 15))

    tk.Label(
        filter_card,
        text="Search Question Papers",
        font=("Arial", 12, "bold"),
        bg=WHITE,
        fg=TEXT
    ).pack(anchor="w", pady=(0, 10))

    search_row = tk.Frame(filter_card, bg=WHITE)
    search_row.pack(fill="x")

    search_entry = tk.Entry(
        search_row,
        textvariable=search_var,
        font=("Arial", 10),
        relief="solid",
        bd=1
    )

    search_entry.pack(
        side="left",
        fill="x",
        expand=True,
        ipady=9
    )

    # Filter row

    filter_row = tk.Frame(filter_card, bg=WHITE)
    filter_row.pack(fill="x", pady=(12, 0))

    def make_filter(parent, variable, values):

        combo = ttk.Combobox(
            parent,
            textvariable=variable,
            values=values,
            state="readonly",
            font=("Arial", 9),
            width=18
        )

        combo.pack(side="left", padx=(0, 8))

        combo.bind(
            "<<ComboboxSelected>>",
            lambda event: refresh_papers()
        )

        return combo

    make_filter(
        filter_row,
        semester_var,
        ["All Semesters"] + SEMESTERS
    )

    subject_combo = make_filter(
    filter_row,
    subject_filter_var,
    ["All Subjects"]
)

    make_filter(
        filter_row,
        type_filter_var,
        ["All Exam Types"] + EXAM_TYPES
    )

    tk.Button(
        filter_row,
        text="Search",
        bg=PRIMARY,
        fg=WHITE,
        relief="flat",
        padx=15,
        cursor="hand2",
        command=lambda: refresh_papers()
    ).pack(side="left", padx=5)

    tk.Button(
        filter_row,
        text="Reset",
        bg="#EEE9FA",
        fg=PRIMARY,
        relief="flat",
        padx=15,
        cursor="hand2",
        command=lambda: reset_filters()
    ).pack(side="left", padx=5)

    # --------------------------------------------------
    # PAPER LIST AREA
    # --------------------------------------------------

    list_card = tk.Frame(
        page,
        bg=WHITE,
        padx=18,
        pady=15
    )

    list_card.pack(fill="both", expand=True)

    list_header = tk.Frame(list_card, bg=WHITE)
    list_header.pack(fill="x", pady=(0, 12))

    tk.Label(
        list_header,
        text="Available Question Papers",
        font=("Arial", 14, "bold"),
        bg=WHITE,
        fg=TEXT
    ).pack(side="left")

    count_label = tk.Label(
        list_header,
        text="0 papers",
        font=("Arial", 9, "bold"),
        bg=WHITE,
        fg=PRIMARY
    )

    count_label.pack(side="right")

    # Scrollable list

    list_container = tk.Frame(list_card, bg=WHITE)
    list_container.pack(fill="both", expand=True)

    canvas = tk.Canvas(
        list_container,
        bg=WHITE,
        highlightthickness=0
    )

    scrollbar = ttk.Scrollbar(
        list_container,
        orient="vertical",
        command=canvas.yview
    )

    paper_list = tk.Frame(canvas, bg=WHITE)

    canvas_window = canvas.create_window(
        (0, 0),
        window=paper_list,
        anchor="nw"
    )

    paper_list.bind(
        "<Configure>",
        lambda event: canvas.configure(
            scrollregion=canvas.bbox("all")
        )
    )

    canvas.bind(
        "<Configure>",
        lambda event: canvas.itemconfigure(
            canvas_window,
            width=event.width
        )
    )

    canvas.configure(
        yscrollcommand=scrollbar.set
    )

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # --------------------------------------------------
    # REFRESH PAPERS
    # --------------------------------------------------

    def refresh_papers():

        for widget in paper_list.winfo_children():
            widget.destroy()

        all_papers = get_papers()

        search_text = search_var.get().strip().lower()
        selected_semester = semester_var.get()
        selected_subject = subject_filter_var.get()
        selected_type = type_filter_var.get()

        subjects = sorted({
            paper[2] for paper in all_papers
        })

        subject_combo["values"] = [
            "All Subjects"
        ] + subjects

        if selected_subject not in subject_combo["values"]:
            subject_filter_var.set("All Subjects")
            selected_subject = "All Subjects"

        filtered = []

        for paper in all_papers:

            title = paper[1].lower()
            subject = paper[2].lower()
            exam_type = paper[4].lower()
            year = paper[5]

            searchable = (
                title + " " + subject + " " + exam_type + " " + year
            )

            if search_text and search_text not in searchable:
                continue

            if (
                selected_semester != "All Semesters"
                and paper[3] != selected_semester
            ):
                continue

            if (
                selected_subject != "All Subjects"
                and paper[2] != selected_subject
            ):
                continue

            if (
                selected_type != "All Exam Types"
                and paper[4] != selected_type
            ):
                continue

            filtered.append(paper)

        count_label.config(
            text=f"{len(filtered)} papers"
        )

        if not filtered:

            tk.Label(
                paper_list,
                text="No question papers found.",
                font=("Arial", 12),
                bg=WHITE,
                fg=MUTED
            ).pack(pady=45)

            return

        for paper in filtered:

            (
                paper_id,
                title,
                subject,
                semester,
                exam_type,
                year,
                file_name,
                file_path,
                uploaded_by,
                uploader_role,
                upload_date
            ) = paper

            paper_card = tk.Frame(
                paper_list,
                bg="#F8F6FC",
                padx=15,
                pady=13
            )

            paper_card.pack(
                fill="x",
                pady=6,
                padx=4
            )

            details = tk.Frame(
                paper_card,
                bg="#F8F6FC"
            )

            details.pack(
                side="left",
                fill="x",
                expand=True
            )

            tk.Label(
                details,
                text=f"📄  {title}",
                font=("Arial", 11, "bold"),
                bg="#F8F6FC",
                fg=TEXT,
                anchor="w",
                wraplength=500
            ).pack(anchor="w")

            tk.Label(
                details,
                text=(
                    f"Subject: {subject}  |  "
                    f"Semester: {semester}  |  "
                    f"Year: {year}"
                ),
                font=("Arial", 9),
                bg="#F8F6FC",
                fg=MUTED
            ).pack(anchor="w", pady=(5, 2))

            tk.Label(
                details,
                text=(
                    f"{exam_type}  •  "
                    f"Uploaded by: {uploaded_by}  •  "
                    f"{upload_date}"
                ),
                font=("Arial", 8),
                bg="#F8F6FC",
                fg=MUTED
            ).pack(anchor="w")

            actions = tk.Frame(
                paper_card,
                bg="#F8F6FC"
            )

            actions.pack(side="right", padx=(8, 0))

            tk.Button(
                actions,
                text="Open",
                bg=PRIMARY,
                fg=WHITE,
                relief="flat",
                padx=12,
                cursor="hand2",
                command=lambda path=file_path:
                    open_paper(path)
            ).pack(pady=3, fill="x")

            tk.Button(
                actions,
                text="Download",
                bg="#E9E2FA",
                fg=PRIMARY,
                relief="flat",
                padx=12,
                cursor="hand2",
                command=lambda path=file_path, name=file_name:
                    download_paper(path, name)
            ).pack(pady=3, fill="x")

            if is_admin or uploaded_by == student_name:

                tk.Button(
                    actions,
                    text="Delete",
                    bg="#FCE8EA",
                    fg=RED,
                    relief="flat",
                    padx=12,
                    cursor="hand2",
                    command=lambda item=paper:
                        delete_paper(item)
                ).pack(pady=3, fill="x")

    # --------------------------------------------------
    # RESET FILTERS
    # --------------------------------------------------

    def reset_filters():

        search_var.set("")
        semester_var.set("All Semesters")
        subject_filter_var.set("All Subjects")
        type_filter_var.set("All Exam Types")

        refresh_papers()

    # --------------------------------------------------
    # SIDEBAR NAVIGATION
    # --------------------------------------------------

    def sidebar_button(label, command):

        tk.Button(
            sidebar,
            text=label,
            font=("Arial", 10),
            bg=SIDEBAR,
            fg=WHITE,
            activebackground=PRIMARY,
            activeforeground=WHITE,
            relief="flat",
            anchor="w",
            padx=22,
            pady=13,
            cursor="hand2",
            command=command
        ).pack(fill="x", padx=8, pady=2)

    sidebar_button(
        "▣  Question Papers",
        refresh_papers
    )

    sidebar_button(
        "⌕  Search Papers",
        lambda: search_entry.focus_set()
    )

    sidebar_button(
        "↻  Refresh Library",
        refresh_papers
    )

    if is_admin or role.lower() == "student":

        sidebar_button(
            "↑  Upload Question Paper",
            upload_paper
        )

    # Back navigation

    tk.Frame(
        sidebar,
        bg="#514467",
        height=1
    ).pack(fill="x", padx=15, pady=(25, 15))

    def go_back():

        if on_back:
            on_back()
        else:
            messagebox.showinfo(
                "Navigation",
                "No back page is connected."
            )

    tk.Button(
        sidebar,
        text="←  Back to Dashboard",
        font=("Arial", 10, "bold"),
        bg=PRIMARY,
        fg=WHITE,
        relief="flat",
        cursor="hand2",
        command=go_back
    ).pack(fill="x", padx=15, pady=10)

    # --------------------------------------------------
    # INITIAL LOAD
    # --------------------------------------------------

    refresh_papers()
