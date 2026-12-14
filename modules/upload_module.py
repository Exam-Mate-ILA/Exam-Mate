import tkinter as tk
from tkinter import filedialog, messagebox
import sqlite3
import os
from datetime import datetime

DB_NAME = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "exammate.db"
)

selected_file = ""


def setup_upload_database():
    with sqlite3.connect(DB_NAME) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS uploaded_papers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_name TEXT,
                file_name TEXT,
                file_path TEXT,
                upload_date TEXT
            )
        """)


def show_upload_page(root, student_name):

    global selected_file

    selected_file = ""

    # Clear previous page
    for widget in root.winfo_children():
        widget.destroy()

    root.title("ExamMate - Upload Chapter")
    root.geometry("1100x650")
    root.configure(bg="#F5F6FA")

    setup_upload_database()

    # ---------------- SIDEBAR ----------------

    sidebar = tk.Frame(root, bg="#252638", width=190)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    tk.Label(
        sidebar,
        text="ExamMate",
        font=("Arial", 21, "bold"),
        bg="#252638",
        fg="white"
    ).pack(pady=30)

    menu_items = [
        "Dashboard",
        "Upload Papers",
        "Question Library",
        "AI Smart Search",
        "AI Answers",
        "Practice Test",
        "Bookmarks",
        "My Performance"
    ]

    for item in menu_items:

        tk.Button(
            sidebar,
            text=item,
            font=("Arial", 10),
            bg="#34364D",
            fg="white",
            activebackground="#5965D8",
            activeforeground="white",
            relief="flat",
            anchor="w",
            padx=20,
            command=lambda x=item: messagebox.showinfo(
                "ExamMate", x + " module coming soon!"
            )
        ).pack(fill="x", padx=10, pady=5, ipady=9)

    tk.Label(
        sidebar,
        text="Welcome, " + student_name,
        font=("Arial", 10),
        bg="#252638",
        fg="white",
        wraplength=160
    ).pack(side="bottom", pady=20)

    # ---------------- MAIN AREA ----------------

    main = tk.Frame(root, bg="#F5F6FA")
    main.pack(side="left", fill="both", expand=True, padx=25, pady=20)

    # Top bar

    top = tk.Frame(main, bg="#F5F6FA")
    top.pack(fill="x", pady=10)

    tk.Label(
        top,
        text="ExamMate Learning Assistant",
        font=("Arial", 17, "bold"),
        bg="#F5F6FA",
        fg="#292B3D"
    ).pack(side="left")

    tk.Label(
        top,
        text="Student Portal",
        font=("Arial", 10),
        bg="#F5F6FA",
        fg="#777777"
    ).pack(side="right")

    # Heading

    tk.Label(
        main,
        text="Upload Chapter",
        font=("Arial", 23, "bold"),
        bg="#F5F6FA",
        fg="#252638"
    ).pack(anchor="w", pady=(20, 5))

    tk.Label(
        main,
        text="Upload your previous-year question papers in PDF format.",
        font=("Arial", 10),
        bg="#F5F6FA",
        fg="#777777"
    ).pack(anchor="w", pady=(0, 20))

    # Content area

    content = tk.Frame(main, bg="#F5F6FA")
    content.pack(fill="both", expand=True)

    left = tk.Frame(content, bg="#F5F6FA")
    left.pack(side="left", fill="both", expand=True)

    right = tk.Frame(content, bg="#F5F6FA", width=230)
    right.pack(side="right", fill="y", padx=(20, 0))
    right.pack_propagate(False)

    # ---------------- UPLOAD CARD ----------------

    upload_card = tk.Frame(
        left,
        bg="white",
        highlightbackground="#DDDFE8",
        highlightthickness=1
    )
    upload_card.pack(fill="x", pady=5)

    tk.Label(
        upload_card,
        text="☁",
        font=("Arial", 40),
        fg="#7862C8",
        bg="white"
    ).pack(pady=(20, 5))

    tk.Label(
        upload_card,
        text="Select Your PDF File",
        font=("Arial", 15, "bold"),
        bg="white",
        fg="#292B3D"
    ).pack(pady=5)

    tk.Label(
        upload_card,
        text="Choose a question paper from your computer",
        font=("Arial", 10),
        bg="white",
        fg="#777777"
    ).pack(pady=5)

    file_label = tk.Label(
        upload_card,
        text="No file selected",
        font=("Arial", 9),
        bg="white",
        fg="#777777"
    )
    file_label.pack(pady=10)

    def browse_file():

        global selected_file

        selected_file = filedialog.askopenfilename(
            title="Select Question Paper",
            filetypes=[("PDF Files", "*.pdf")]
        )

        if selected_file:
            file_label.config(
                text=os.path.basename(selected_file),
                fg="#2864D9"
            )

    tk.Button(
        upload_card,
        text="Browse Files",
        command=browse_file,
        bg="#6252A5",
        fg="white",
        font=("Arial", 10, "bold"),
        relief="flat",
        cursor="hand2"
    ).pack(pady=10, ipadx=20, ipady=7)

    def upload_file():

        global selected_file

        if not selected_file:
            messagebox.showwarning(
                "Select File",
                "Please select a PDF file first."
            )
            return

        try:
            with sqlite3.connect(DB_NAME) as con:

                con.execute("""
                    INSERT INTO uploaded_papers
                    (student_name, file_name, file_path, upload_date)
                    VALUES (?, ?, ?, ?)
                """, (
                    student_name,
                    os.path.basename(selected_file),
                    selected_file,
                    datetime.now().strftime("%d-%m-%Y %H:%M")
                ))

            messagebox.showinfo(
                "Success",
                "Question paper uploaded successfully!"
            )

            selected_file = ""
            file_label.config(
                text="No file selected",
                fg="#777777"
            )

            show_uploaded_files()

        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    tk.Button(
        upload_card,
        text="Upload PDF",
        command=upload_file,
        bg="#2864E8",
        fg="white",
        font=("Arial", 10, "bold"),
        relief="flat",
        cursor="hand2"
    ).pack(pady=(5, 25), ipadx=20, ipady=7)

    # ---------------- UPLOADED FILES ----------------

    tk.Label(
        left,
        text="Uploaded Question Papers",
        font=("Arial", 15, "bold"),
        bg="#F5F6FA",
        fg="#292B3D"
    ).pack(anchor="w", pady=(25, 10))

    file_list = tk.Frame(left, bg="#F5F6FA")
    file_list.pack(fill="both", expand=True)

    def show_uploaded_files():

        for widget in file_list.winfo_children():
            widget.destroy()

        with sqlite3.connect(DB_NAME) as con:
            records = con.execute("""
                SELECT file_name, file_path, upload_date
                FROM uploaded_papers
                WHERE student_name=?
                ORDER BY id DESC
            """, (student_name,)).fetchall()

        if not records:
            tk.Label(
                file_list,
                text="No question papers uploaded yet.",
                bg="#F5F6FA",
                fg="#777777",
                font=("Arial", 10)
            ).pack(anchor="w", pady=10)
            return

        for name, path, date in records:

            row = tk.Frame(
                file_list,
                bg="white",
                highlightbackground="#DDDFE8",
                highlightthickness=1
            )
            row.pack(fill="x", pady=4)

            tk.Label(
                row,
                text="📄 " + name,
                bg="white",
                fg="#30343B",
                font=("Arial", 9, "bold")
            ).pack(side="left", padx=10, pady=12)

            tk.Label(
                row,
                text=date,
                bg="white",
                fg="#777777",
                font=("Arial", 8)
            ).pack(side="right", padx=10)

    show_uploaded_files()

    # ---------------- RIGHT PANEL ----------------

    info = tk.Frame(right, bg="white")
    info.pack(fill="x", pady=5)

    tk.Label(
        info,
        text="What You'll Get",
        font=("Arial", 14, "bold"),
        bg="white",
        fg="#292B3D"
    ).pack(anchor="w", padx=15, pady=15)

    benefits = [
        "✓  Question Search",
        "✓  Important Questions",
        "✓  AI Answer Generation",
        "✓  Repeated Questions",
        "✓  Practice Tests"
    ]

    for benefit in benefits:
        tk.Label(
            info,
            text=benefit,
            font=("Arial", 9),
            bg="white",
            fg="#555555"
        ).pack(anchor="w", padx=15, pady=9)

    tips = tk.Frame(right, bg="#292B3D")
    tips.pack(fill="x", pady=15)

    tk.Label(
        tips,
        text="✦ Study Tips",
        font=("Arial", 13, "bold"),
        bg="#292B3D",
        fg="white"
    ).pack(anchor="w", padx=15, pady=15)

    tk.Label(
        tips,
        text=(
            "• Upload clear PDF files.\n\n"
            "• Use previous-year papers.\n\n"
            "• Practise important questions.\n\n"
            "• Revise before examinations."
        ),
        font=("Arial", 9),
        bg="#292B3D",
        fg="white",
        justify="left",
        wraplength=190
    ).pack(anchor="w", padx=15, pady=(0, 20))

    # Logout

    tk.Button(
        right,
        text="Logout",
        command=lambda: messagebox.showinfo(
            "ExamMate", "Please close the application to log out."
        ),
        bg="#D93636",
        fg="white",
        relief="flat",
        font=("Arial", 10)
    ).pack(fill="x", pady=10)