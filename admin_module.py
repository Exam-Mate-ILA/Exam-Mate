
import tkinter as tk
from tkinter import ttk, messagebox
from database import connect_db
from contextlib import closing
import hashlib
import secrets
import re


# ==================================================
# DATABASE SETUP
# ==================================================

def setup_database():

    with closing(connect_db()) as con:

        con.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_salt TEXT NOT NULL,
                password_hash TEXT NOT NULL
            )
        """)

        con.commit()


# ==================================================
# PASSWORD HASHING
# ==================================================

def hash_password(password, salt):

    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        200000
    ).hex()


# ==================================================
# CLEAR SCREEN
# ==================================================

def clear_screen(parent):

    for widget in parent.winfo_children():
        widget.destroy()


# ==================================================
# AUTHENTICATION CARD DESIGN
# ==================================================

def create_card(parent, title, subtitle, height=500):

    clear_screen(parent)
    parent.configure(bg="#7950A9")

    card = tk.Frame(
        parent,
        bg="white",
        width=420,
        height=height
    )

    card.place(relx=0.5, rely=0.5, anchor="center")
    card.pack_propagate(False)

    tk.Label(
        card,
        text="▣ ExamMate",
        font=("Arial", 23, "bold"),
        fg="#2864D9",
        bg="white"
    ).pack(pady=(30, 10))

    tk.Label(
        card,
        text=title,
        font=("Arial", 18, "bold"),
        bg="white",
        fg="#263238"
    ).pack(pady=5)

    tk.Label(
        card,
        text=subtitle,
        font=("Arial", 10),
        bg="white",
        fg="#777777"
    ).pack(pady=(0, 20))

    return card


# ==================================================
# INPUT FIELD
# ==================================================

def add_field(card, label, show=None):

    tk.Label(
        card,
        text=label,
        font=("Arial", 10, "bold"),
        bg="white",
        fg="#30343B"
    ).pack(anchor="w", padx=35, pady=(5, 4))

    entry = tk.Entry(
        card,
        font=("Arial", 11),
        relief="solid",
        bd=1,
        show=show
    )

    entry.pack(
        fill="x",
        padx=35,
        ipady=7,
        pady=(0, 10)
    )

    return entry


# ==================================================
# ADMIN REGISTRATION
# ==================================================

def show_admin_register(parent, on_back=None):

    setup_database()

    card = create_card(
        parent,
        "Admin Registration",
        "Create your ExamMate admin account",
        510
    )

    name_entry = add_field(card, "Full Name")
    email_entry = add_field(card, "Email ID")

    password_entry = add_field(
        card,
        "Create Password",
        show="*"
    )

    def register_admin():

        name = name_entry.get().strip()
        email = email_entry.get().strip()
        password = password_entry.get()

        if not name or not email or not password:

            messagebox.showwarning(
                "Missing Details",
                "Please fill in all fields."
            )
            return

        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):

            messagebox.showerror(
                "Invalid Email",
                "Enter a valid email address."
            )
            return

        if len(password) < 6:

            messagebox.showerror(
                "Weak Password",
                "Password must contain at least 6 characters."
            )
            return

        salt = secrets.token_hex(16)
        password_hash = hash_password(password, salt)

        try:

            with closing(connect_db()) as con:

                con.execute("""
                    INSERT INTO admins
                    (full_name, email, password_salt, password_hash)
                    VALUES (?, ?, ?, ?)
                """, (
                    name,
                    email,
                    salt,
                    password_hash
                ))

                con.commit()

            messagebox.showinfo(
                "Success",
                "Admin account created successfully!"
            )

            show_admin_login(parent, on_back)

        except Exception as error:

            if "UNIQUE constraint failed" in str(error):

                messagebox.showerror(
                    "Already Registered",
                    "This email is already registered."
                )

            else:

                messagebox.showerror(
                    "Database Error",
                    str(error)
                )

    tk.Button(
        card,
        text="Create Account",
        command=register_admin,
        bg="#2864E8",
        fg="white",
        font=("Arial", 11, "bold"),
        relief="flat",
        cursor="hand2"
    ).pack(fill="x", padx=35, ipady=9, pady=15)

    tk.Button(
        card,
        text="Already have an account? Login",
        command=lambda: show_admin_login(parent, on_back),
        bg="white",
        fg="#2864D9",
        relief="flat",
        cursor="hand2"
    ).pack()

    if on_back:

        tk.Button(
            card,
            text="Back",
            command=on_back,
            bg="white",
            fg="#555555",
            relief="flat",
            cursor="hand2"
        ).pack(pady=5)


# ==================================================
# ADMIN LOGIN
# ==================================================

def show_admin_login(parent, on_back=None):

    setup_database()

    card = create_card(
        parent,
        "Admin Login",
        "Login to your ExamMate admin account",
        440
    )

    email_entry = add_field(card, "Email ID")

    password_entry = add_field(
        card,
        "Password",
        show="*"
    )

    def login_admin():

        email = email_entry.get().strip()
        password = password_entry.get()

        if not email or not password:

            messagebox.showwarning(
                "Missing Details",
                "Enter your email and password."
            )
            return

        try:

            with closing(connect_db()) as con:

                admin = con.execute("""
                    SELECT full_name, password_salt, password_hash
                    FROM admins
                    WHERE email = ?
                """, (email,)).fetchone()

            if admin is None:

                messagebox.showerror(
                    "Login Failed",
                    "Admin account not found."
                )
                return

            entered_hash = hash_password(
                password,
                admin[1]
            )

            if secrets.compare_digest(entered_hash, admin[2]):

                messagebox.showinfo(
                    "Login Successful",
                    "Welcome to ExamMate Admin!"
                )

                show_admin_dashboard(
                    parent,
                    admin[0],
                    on_back
                )

            else:

                messagebox.showerror(
                    "Login Failed",
                    "Incorrect password."
                )

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    tk.Button(
        card,
        text="Login",
        command=login_admin,
        bg="#2864E8",
        fg="white",
        font=("Arial", 11, "bold"),
        relief="flat",
        cursor="hand2"
    ).pack(fill="x", padx=35, ipady=9, pady=15)

    tk.Button(
        card,
        text="New Admin? Create Account",
        command=lambda: show_admin_register(parent, on_back),
        bg="white",
        fg="#2864D9",
        relief="flat",
        cursor="hand2"
    ).pack()

    if on_back:

        tk.Button(
            card,
            text="Back",
            command=on_back,
            bg="white",
            fg="#555555",
            relief="flat",
            cursor="hand2"
        ).pack(pady=5)


# ==================================================
# DASHBOARD STATISTICS
# ==================================================

def get_dashboard_stats():

    with closing(connect_db()) as con:

        subjects = con.execute(
            "SELECT COUNT(*) FROM subjects"
        ).fetchone()[0]

        answers = con.execute(
            "SELECT COUNT(*) FROM answers"
        ).fetchone()[0]

        papers = con.execute(
            "SELECT COUNT(*) FROM paper_files"
        ).fetchone()[0]

    return subjects, answers, papers


# ==================================================
# ADMIN DASHBOARD
# ==================================================

def show_admin_dashboard(parent, admin_name, on_logout=None):

    clear_screen(parent)
    parent.configure(bg="#F4F1F8")

    # MAIN LAYOUT

    main_frame = tk.Frame(
        parent,
        bg="#F4F1F8"
    )

    main_frame.pack(
        fill="both",
        expand=True
    )

    # ==================================================
    # SIDEBAR
    # ==================================================

    sidebar = tk.Frame(
        main_frame,
        bg="#302044",
        width=220
    )

    sidebar.pack(
        side="left",
        fill="y"
    )

    sidebar.pack_propagate(False)

    tk.Label(
        sidebar,
        text="▣ ExamMate",
        font=("Arial", 22, "bold"),
        bg="#302044",
        fg="white"
    ).pack(pady=(30, 8))

    tk.Label(
        sidebar,
        text="ADMIN PANEL",
        font=("Arial", 9, "bold"),
        bg="#302044",
        fg="#BDA8D4"
    ).pack(pady=(0, 35))

    # CONTENT AREA

    content = tk.Frame(
        main_frame,
        bg="#F4F1F8"
    )

    content.pack(
        side="right",
        fill="both",
        expand=True
    )

    # ==================================================
    # CLEAR CONTENT
    # ==================================================

    def clear_content():

        for widget in content.winfo_children():
            widget.destroy()

    # ==================================================
    # HEADER
    # ==================================================

    def create_header(title):

        header = tk.Frame(
            content,
            bg="white",
            height=75
        )

        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text=title,
            font=("Arial", 19, "bold"),
            bg="white",
            fg="#302044"
        ).pack(
            side="left",
            padx=25
        )

        tk.Label(
            header,
            text="Admin: " + admin_name,
            font=("Arial", 10, "bold"),
            bg="white",
            fg="#7950A9"
        ).pack(
            side="right",
            padx=25
        )

    # ==================================================
    # DASHBOARD HOME
    # ==================================================

    def show_home():

        clear_content()

        create_header("Dashboard Overview")

        body = tk.Frame(
            content,
            bg="#F4F1F8"
        )

        body.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=25
        )

        tk.Label(
            body,
            text="Welcome back, " + admin_name + "!",
            font=("Arial", 21, "bold"),
            bg="#F4F1F8",
            fg="#302044"
        ).pack(anchor="w")

        tk.Label(
            body,
            text="Here is your ExamMate application overview.",
            font=("Arial", 10),
            bg="#F4F1F8",
            fg="#777777"
        ).pack(
            anchor="w",
            pady=(5, 25)
        )

        try:

            subject_count, answer_count, paper_count = (
                get_dashboard_stats()
            )

            stats_error = None

        except Exception as error:

            subject_count = 0
            answer_count = 0
            paper_count = 0
            stats_error = str(error)

        if stats_error:

            tk.Label(
                body,
                text="Unable to load statistics: " + stats_error,
                bg="#F4F1F8",
                fg="#D93636",
                wraplength=650
            ).pack(anchor="w", pady=10)

        # STATISTICS CARDS

        cards_frame = tk.Frame(
            body,
            bg="#F4F1F8"
        )

        cards_frame.pack(fill="x")

        stats = [
            ("Total Subjects", subject_count, "#7950A9"),
            ("Total Answers", answer_count, "#2864D9"),
            ("Question Papers", paper_count, "#159B83")
        ]

        for title, count, color in stats:

            card = tk.Frame(
                cards_frame,
                bg="white",
                height=140
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=(0, 12)
            )

            card.pack_propagate(False)

            tk.Frame(
                card,
                bg=color,
                width=5
            ).pack(
                side="left",
                fill="y"
            )

            tk.Label(
                card,
                text=title,
                font=("Arial", 11, "bold"),
                bg="white",
                fg="#777777"
            ).pack(
                anchor="w",
                padx=18,
                pady=(25, 8)
            )

            tk.Label(
                card,
                text=str(count),
                font=("Arial", 26, "bold"),
                bg="white",
                fg="#302044"
            ).pack(
                anchor="w",
                padx=18
            )

        # QUICK INFORMATION

        info = tk.Frame(
            body,
            bg="white"
        )

        info.pack(
            fill="x",
            pady=30
        )

        tk.Label(
            info,
            text="Quick Information",
            font=("Arial", 15, "bold"),
            bg="white",
            fg="#302044"
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 10)
        )

        tk.Label(
            info,
            text=(
                "Welcome to the ExamMate Administration Panel.\n"
                "Use the sidebar to manage academic resources.\n"
                "Monitor your subjects, answers and question papers."
            ),
            font=("Arial", 10),
            bg="white",
            fg="#666666",
            justify="left"
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 20)
        )

    # ==================================================
    # TABLE PAGES
    # ==================================================

    def show_table_page(title, query, columns):

        clear_content()

        create_header(title)

        body = tk.Frame(
            content,
            bg="#F4F1F8"
        )

        body.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=25
        )

        try:

            with closing(connect_db()) as con:
                records = con.execute(query).fetchall()

            table_frame = tk.Frame(body)
            table_frame.pack(
                fill="both",
                expand=True
            )

            tree = ttk.Treeview(
                table_frame,
                columns=columns,
                show="headings"
            )

            for column in columns:

                tree.heading(
                    column,
                    text=column.replace("_", " ").title()
                )

                tree.column(
                    column,
                    width=130,
                    anchor="center"
                )

            scrollbar = ttk.Scrollbar(
                table_frame,
                orient="vertical",
                command=tree.yview
            )

            tree.configure(
                yscrollcommand=scrollbar.set
            )

            tree.pack(
                side="left",
                fill="both",
                expand=True
            )

            scrollbar.pack(
                side="right",
                fill="y"
            )

            for record in records:
                tree.insert("", "end", values=record)

            if not records:

                tk.Label(
                    body,
                    text="No records available yet.",
                    font=("Arial", 11),
                    bg="#F4F1F8",
                    fg="#777777"
                ).pack(pady=15)

        except Exception as error:

            tk.Label(
                body,
                text="Unable to load records:\n" + str(error),
                bg="#F4F1F8",
                fg="#D93636",
                wraplength=650
            ).pack(pady=20)

    # ==================================================
    # PLACEHOLDER PAGES
    # ==================================================

    def show_coming_soon(title):

        clear_content()

        create_header(title)

        tk.Label(
            content,
            text=title + " Management",
            font=("Arial", 22, "bold"),
            bg="#F4F1F8",
            fg="#302044"
        ).pack(pady=(120, 15))

        tk.Label(
            content,
            text="This section will be developed in the next stage.",
            font=("Arial", 11),
            bg="#F4F1F8",
            fg="#777777"
        ).pack()

    # ==================================================
    # SIDEBAR NAVIGATION
    # ==================================================

    menu_items = [

        ("Dashboard", show_home),

        (
            "Subject Management",
            lambda: show_table_page(
                "Subject Management",
                "SELECT * FROM subjects",
                ("subject_id", "subject_name", "semester")
            )
        ),

        (
            "Answer Management",
            lambda: show_table_page(
                "Answer Management",
                "SELECT * FROM answers",
                (
                    "answer_id",
                    "subject_id",
                    "question",
                    "answer",
                    "marks"
                )
            )
        ),

        (
            "Question Papers",
            lambda: show_table_page(
                "Question Papers",
                "SELECT * FROM paper_files",
                (
                    "paper_id",
                    "department",
                    "semester",
                    "subject",
                    "exam_name",
                    "exam_year",
                    "question_file",
                    "answer_file"
                )
            )
        ),

        (
            "Student Management",
            lambda: show_coming_soon("Student")
        ),

        (
            "Study Materials",
            lambda: show_coming_soon("Study Materials")
        ),

        (
            "Analytics",
            lambda: show_coming_soon("Analytics")
        ),

        (
            "Settings",
            lambda: show_coming_soon("Settings")
        )
    ]

    for title, command in menu_items:

        tk.Button(
            sidebar,
            text="  " + title,
            command=command,
            bg="#302044",
            fg="white",
            activebackground="#7950A9",
            activeforeground="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            anchor="w",
            cursor="hand2",
            padx=15,
            pady=12
        ).pack(
            fill="x",
            padx=8,
            pady=3
        )

    # ==================================================
    # LOGOUT
    # ==================================================

    tk.Frame(
        sidebar,
        bg="#59436D",
        height=1
    ).pack(
        fill="x",
        padx=15,
        pady=20
    )

    def logout():

        confirm = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        )

        if confirm:

            if on_logout:
                on_logout()
            else:
                show_admin_login(parent)

    tk.Button(
        sidebar,
        text="  Logout",
        command=logout,
        bg="#B83245",
        fg="white",
        activebackground="#D93636",
        activeforeground="white",
        font=("Arial", 10, "bold"),
        relief="flat",
        anchor="w",
        cursor="hand2",
        padx=15,
        pady=12
    ).pack(
        fill="x",
        padx=8,
        side="bottom",
        pady=20
    )

    # OPEN DASHBOARD AFTER LOGIN

    show_home()
