import tkinter as tk
from tkinter import filedialog, messagebox
import sqlite3
import os
import shutil
from datetime import datetime

# Keep this DB name same as user_module.py
DB_NAME = "exammate.db"

# Uploaded PDFs are copied into this folder inside the project
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

BG = "#F4F6FA"
WHITE = "#FFFFFF"
PRIMARY = "#6554C0"
PRIMARY_DARK = "#5141A8"
TEXT = "#20243A"
MUTED = "#85899B"
BORDER = "#E8EAF1"
GREEN = "#2EAD72"
RED = "#D94B55"


def setup_upload_database():
    """Create the upload table without changing the students table."""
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


def make_button(parent, text, command, bg=PRIMARY, fg=WHITE,
                font_size=9, padx=14, pady=8):
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=PRIMARY_DARK if bg == PRIMARY else bg,
        activeforeground=fg,
        relief="flat",
        bd=0,
        cursor="hand2",
        font=("Segoe UI", font_size, "bold"),
        padx=padx,
        pady=pady
    )


def show_upload_page(root, student_name, logout_callback=None):
    """Display the modern upload page after successful student login."""
    setup_upload_database()

    for widget in root.winfo_children():
        widget.destroy()

    root.title("ExamMate - Student Workspace")
    root.state("zoomed")
    root.minsize(1050, 680)
    root.configure(bg=BG)
    # Main application layout
    app = tk.Frame(root, bg=BG)
    app.pack(fill="both", expand=True)

    # ---------------- SIDEBAR ----------------
    sidebar = tk.Frame(app, bg=WHITE, width=210)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    tk.Label(
        sidebar, text="▣  ExamMate",
        font=("Segoe UI", 19, "bold"),
        bg=WHITE, fg=PRIMARY
    ).pack(anchor="w", padx=19, pady=(27, 35))

   
    # ---------------- SIDEBAR MENU ----------------

    def open_question_papers():
        from modules.question_papers_module import show_question_papers_page

        show_question_papers_page(
            root,
            student_name,
            role="student",
            on_back=lambda: show_upload_page(
                root, student_name, logout_callback
            )
        )

    menu_items = [
        ("▦", "Dashboard"),
        ("▤", "Upload Chapter"),
        ("▣", "Question Papers"),
        ("⌕", "AI Smart Search"),
        ("✦", "AI Answer Assistant"),
        ("▥", "Repeated Questions"),
        ("◷", "AI Practice Test"),
        ("▧", "My Bookmarks"),
    ]

    for symbol, item in menu_items:
        selected = item == "Upload Chapter"

        if item == "Question Papers":
            action = open_question_papers
        elif item == "Upload Chapter":
            # Reopen the current upload workspace.
            action = lambda: show_upload_page(
                root, student_name, logout_callback
            )
        else:
            action = lambda name=item: messagebox.showinfo(
                "ExamMate",
                name + " module will be connected next."
            )

        tk.Button(
            sidebar,
            text=f"{symbol}   {item}",
            anchor="w",
            command=action,
            bg="#EEEAFE" if selected else WHITE,
            fg=PRIMARY if selected else "#606579",
            activebackground="#EEEAFE",
            activeforeground=PRIMARY,
            relief="flat",
            bd=0,
            font=("Segoe UI", 9, "bold" if selected else "normal"),
            padx=17,
            pady=12,
            cursor="hand2"
        ).pack(fill="x", padx=10, pady=2)

    tk.Frame(sidebar, bg=BORDER, height=1).pack(
        fill="x", padx=17, pady=(20, 13)
    )

    tk.Label(
        sidebar, text="STUDENT ACCOUNT",
        bg=WHITE, fg=MUTED,
        font=("Segoe UI", 8, "bold")
    ).pack(anchor="w", padx=19, pady=(2, 8))

    tk.Label(
        sidebar, text="👤  " + student_name,
        bg=WHITE, fg=TEXT,
        font=("Segoe UI", 9, "bold"),
        wraplength=170, justify="left"
    ).pack(anchor="w", padx=19)

    def logout():
        if logout_callback:
            logout_callback()
        else:
            messagebox.showinfo(
                "Logout",
                "To return to login, connect the logout callback in user_module.py."
            )

    make_button(
        sidebar, "Logout", logout,
        bg="#FCEBEC", fg=RED,
        font_size=9, pady=9
    ).pack(side="bottom", fill="x", padx=17, pady=20)

    # ---------------- MAIN CONTENT ----------------
    main = tk.Frame(app, bg=BG)
    main.pack(side="left", fill="both", expand=True)

    topbar = tk.Frame(main, bg=WHITE, height=62)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)

    tk.Label(
        topbar, text="ExamMate  /  Student Workspace",
        bg=WHITE, fg=MUTED,
        font=("Segoe UI", 9)
    ).pack(side="left", padx=25)

    tk.Label(
        topbar, text="●  STUDENT PORTAL",
        bg=WHITE, fg=PRIMARY,
        font=("Segoe UI", 9, "bold")
    ).pack(side="right", padx=25)

    content = tk.Frame(main, bg=BG)
    content.pack(fill="both", expand=True, padx=27, pady=20)

    # Page heading
    heading = tk.Frame(content, bg=BG)
    heading.pack(fill="x", pady=(0, 18))

    heading_left = tk.Frame(heading, bg=BG)
    heading_left.pack(side="left")

    tk.Label(
        heading_left, text="Upload Chapter",
        bg=BG, fg=TEXT,
        font=("Segoe UI", 22, "bold")
    ).pack(anchor="w")

    tk.Label(
        heading_left,
        text="Upload your PDF chapter and organize your study materials.",
        bg=BG, fg=MUTED,
        font=("Segoe UI", 9)
    ).pack(anchor="w", pady=(4, 0))

    make_button(
        heading, "✦  Start study session",
        lambda: messagebox.showinfo(
            "Study Session",
            "Study session functionality can be added here."
        ),
        font_size=9, pady=9
    ).pack(side="right", anchor="n")

    body = tk.Frame(content, bg=BG)
    body.pack(fill="both", expand=True)

    left = tk.Frame(body, bg=BG)
    left.pack(side="left", fill="both", expand=True, padx=(0, 17))

    right = tk.Frame(body, bg=BG, width=245)
    right.pack(side="right", fill="y")
    right.pack_propagate(False)

    # ---------------- UPLOAD CARD ----------------
    upload_card = tk.Frame(
        left, bg=WHITE,
        highlightthickness=1, highlightbackground=BORDER,
        padx=19, pady=15
    )
    upload_card.pack(fill="x")

    tk.Label(
        upload_card, text="Add your study material",
        bg=WHITE, fg=TEXT,
        font=("Segoe UI", 12, "bold")
    ).pack(anchor="w")

    drop_area = tk.Frame(
        upload_card, bg="#FBFAFF",
        highlightthickness=1, highlightbackground="#D8D2F0",
        height=205
    )
    drop_area.pack(fill="x", pady=(13, 10))
    drop_area.pack_propagate(False)

    tk.Label(
        drop_area, text="☁",
        bg="#EDE9FF", fg=PRIMARY,
        font=("Segoe UI", 27, "bold"),
        width=3, height=1
    ).pack(pady=(19, 7))

    tk.Label(
        drop_area, text="Select your PDF file",
        bg="#FBFAFF", fg=TEXT,
        font=("Segoe UI", 11, "bold")
    ).pack()

    tk.Label(
        drop_area, text="Browse your computer and choose a chapter PDF",
        bg="#FBFAFF", fg=MUTED,
        font=("Segoe UI", 8)
    ).pack(pady=(4, 8))

    selected_file_label = tk.Label(
        drop_area, text="No file selected",
        bg="#FBFAFF", fg=MUTED,
        font=("Segoe UI", 8)
    )
    selected_file_label.pack(pady=(0, 7))

    selected_file = {"path": ""}

    def browse_file():
        path = filedialog.askopenfilename(
            title="Choose a PDF chapter",
            filetypes=[("PDF files", "*.pdf")]
        )
        if path:
            selected_file["path"] = path
            selected_file_label.config(
                text=os.path.basename(path),
                fg=PRIMARY
            )

    make_button(
        drop_area, "▣  Browse Files", browse_file,
        font_size=9, padx=18, pady=7
    ).pack()

    tk.Label(
        upload_card,
        text="PDF files only  •  Upload one chapter at a time",
        bg=WHITE, fg=MUTED,
        font=("Segoe UI", 8)
    ).pack()

    # ---------------- UPLOADED FILES ----------------
    files_heading = tk.Frame(left, bg=BG)
    files_heading.pack(fill="x", pady=(19, 9))

    tk.Label(
        files_heading, text="Uploaded Chapters",
        bg=BG, fg=TEXT,
        font=("Segoe UI", 12, "bold")
    ).pack(side="left")

    files_panel = tk.Frame(
        left, bg=WHITE,
        highlightthickness=1, highlightbackground=BORDER,
        padx=11, pady=9
    )
    files_panel.pack(fill="both", expand=True)

    file_list = tk.Frame(files_panel, bg=WHITE)
    file_list.pack(fill="both", expand=True)

    def refresh_files():
        for widget in file_list.winfo_children():
            widget.destroy()

        with sqlite3.connect(DB_NAME) as con:
            records = con.execute("""
                SELECT id, file_name, file_path, upload_date
                FROM uploaded_papers
                WHERE student_name=?
                ORDER BY id DESC
            """, (student_name,)).fetchall()

        if not records:
            tk.Label(
                file_list,
                text="No chapters uploaded yet. Browse Files to add your first PDF.",
                bg=WHITE, fg=MUTED,
                font=("Segoe UI", 9),
                wraplength=560, pady=22
            ).pack(fill="x")
            return

        for file_id, name, path, date in records:
            row = tk.Frame(
                file_list, bg=WHITE,
                highlightthickness=1, highlightbackground=BORDER,
                padx=9, pady=8
            )
            row.pack(fill="x", pady=4)

            tk.Label(
                row, text="PDF",
                bg="#EAF7F0", fg=GREEN,
                font=("Segoe UI", 8, "bold"),
                padx=9, pady=7
            ).pack(side="left", padx=(0, 9))

            details = tk.Frame(row, bg=WHITE)
            details.pack(side="left", fill="x", expand=True)

            tk.Label(
                details, text=name,
                bg=WHITE, fg=TEXT,
                font=("Segoe UI", 9, "bold"),
                wraplength=300, justify="left"
            ).pack(anchor="w")

            tk.Label(
                details, text="Uploaded: " + date,
                bg=WHITE, fg=MUTED,
                font=("Segoe UI", 8)
            ).pack(anchor="w", pady=(3, 0))

            def open_file(file_path=path):
                if not os.path.exists(file_path):
                    messagebox.showerror("File missing", "The PDF file cannot be found.")
                    return
                try:
                    os.startfile(file_path)
                except Exception as error:
                    messagebox.showerror("Cannot open PDF", str(error))

            def remove_file(record_id=file_id, file_path=path):
                if not messagebox.askyesno(
                    "Remove PDF", "Do you want to remove this uploaded PDF?"
                ):
                    return
                try:
                    with sqlite3.connect(DB_NAME) as con:
                        con.execute(
                            "DELETE FROM uploaded_papers WHERE id=? AND student_name=?",
                            (record_id, student_name)
                        )
                    if os.path.exists(file_path):
                        os.remove(file_path)
                    refresh_files()
                except (OSError, sqlite3.Error) as error:
                    messagebox.showerror("Remove failed", str(error))

            make_button(
                row, "Open", open_file,
                bg="#F0EDFF", fg=PRIMARY,
                font_size=8, padx=10, pady=6
            ).pack(side="right", padx=(5, 0))

            make_button(
                row, "Remove", remove_file,
                bg="#FCEBEC", fg=RED,
                font_size=8, padx=9, pady=6
            ).pack(side="right")

    def upload_file():
        path = selected_file["path"]

        if not path:
            messagebox.showwarning("Select PDF", "Please browse and select a PDF file first.")
            return

        if not os.path.isfile(path) or not path.lower().endswith(".pdf"):
            messagebox.showerror("Invalid file", "Please select a valid PDF file.")
            return

        try:
            file_name = os.path.basename(path)
            destination = os.path.join(UPLOAD_DIR, file_name)

            # Do not overwrite an existing uploaded file.
            if os.path.exists(destination):
                base, extension = os.path.splitext(file_name)
                stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                file_name = f"{base}_{stamp}{extension}"
                destination = os.path.join(UPLOAD_DIR, file_name)

            shutil.copy2(path, destination)

            with sqlite3.connect(DB_NAME) as con:
                con.execute("""
                    INSERT INTO uploaded_papers
                    (student_name, file_name, file_path, upload_date)
                    VALUES (?, ?, ?, ?)
                """, (
                    student_name,
                    file_name,
                    destination,
                    datetime.now().strftime("%d %b %Y, %I:%M %p")
                ))

            selected_file["path"] = ""
            selected_file_label.config(text="No file selected", fg=MUTED)
            messagebox.showinfo("Success", "PDF uploaded successfully!")
            refresh_files()

        except (OSError, sqlite3.Error) as error:
            messagebox.showerror("Upload failed", str(error))

    make_button(
        upload_card, "Upload PDF", upload_file,
        font_size=9, padx=20, pady=8
    ).pack(pady=(8, 3))

    refresh_files()

    # ---------------- RIGHT INFORMATION PANEL ----------------
    info = tk.Frame(
        right, bg=WHITE,
        highlightthickness=1, highlightbackground=BORDER,
        padx=14, pady=14
    )
    info.pack(fill="x")

    tk.Label(
        info, text="What you'll get",
        bg=WHITE, fg=TEXT,
        font=("Segoe UI", 11, "bold")
    ).pack(anchor="w", pady=(0, 10))

    benefits = [
        ("▤", "Page summary", "Quick overview of chapter pages"),
        ("✦", "Key concepts", "Important topics to revise"),
        ("◉", "Definitions", "Simple explanations of terms"),
        ("∑", "Formula breakdown", "Step-by-step explanations"),
        ("✓", "Practice quiz", "Test your understanding"),
    ]

    for symbol, title, description in benefits:
        item = tk.Frame(info, bg=WHITE)
        item.pack(fill="x", pady=6)

        tk.Label(
            item, text=symbol,
            bg="#F0EDFF", fg=PRIMARY,
            font=("Segoe UI", 11, "bold"),
            width=3, pady=5
        ).pack(side="left", padx=(0, 8))

        words = tk.Frame(item, bg=WHITE)
        words.pack(side="left", fill="x", expand=True)

        tk.Label(
            words, text=title,
            bg=WHITE, fg=TEXT,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w")

        tk.Label(
            words, text=description,
            bg=WHITE, fg=MUTED,
            font=("Segoe UI", 7),
            wraplength=155, justify="left"
        ).pack(anchor="w")

    tips = tk.Frame(right, bg="#272A38", padx=15, pady=14)
    tips.pack(fill="x", pady=12)

    tk.Label(
        tips, text="✦  Tips for best results",
        bg="#272A38", fg=WHITE,
        font=("Segoe UI", 9, "bold")
    ).pack(anchor="w", pady=(0, 8))

    for tip in [
        "Upload one chapter at a time.",
        "Use clear, readable PDF files.",
        "Text-based PDFs work best.",
    ]:
        tk.Label(
            tips, text="•  " + tip,
            bg="#272A38", fg="#D8DAE3",
            font=("Segoe UI", 8),
            wraplength=195, justify="left"
        ).pack(anchor="w", pady=4)

    storage = tk.Frame(
        right, bg=WHITE,
        highlightthickness=1, highlightbackground=BORDER,
        padx=13, pady=11
    )
    storage.pack(fill="x")

    tk.Label(
        storage, text="Storage",
        bg=WHITE, fg=TEXT,
        font=("Segoe UI", 9, "bold")
    ).pack(anchor="w")

    tk.Label(
        storage,
        text="Your uploaded PDFs are saved in the project's uploads folder.",
        bg=WHITE, fg=MUTED,
        font=("Segoe UI", 8),
        wraplength=205, justify="left"
    ).pack(anchor="w", pady=(5, 0))
