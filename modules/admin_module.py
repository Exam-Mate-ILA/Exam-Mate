import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from database import connect_db
import hashlib
import secrets
import re

DB_NAME = "exammate.db"


# DATABASE SETUP
def setup_database():
    with connect_db() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS student_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                semester TEXT NOT NULL,
                department TEXT NOT NULL,
                password_salt TEXT,
                password_hash TEXT
            )
        """)

        # Add password columns to your existing database if needed
        columns = [
            row[1] for row in
            con.execute("PRAGMA table_info(student_profiles)")
        ]

        if "password_salt" not in columns:
            con.execute(
                "ALTER TABLE student_profiles ADD COLUMN password_salt TEXT"
            )

        if "password_hash" not in columns:
            con.execute(
                "ALTER TABLE student_profiles ADD COLUMN password_hash TEXT"
            )


# PASSWORD HASHING
def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        200000
    ).hex()


# CLEAR WINDOW
def clear_screen():
    for widget in root.winfo_children():
        widget.destroy()


# COMMON DESIGN
def create_card(title, subtitle, height=500):
    clear_screen()
    root.configure(bg="#7950A9")

    card = tk.Frame(
        root,
        bg="white",
        width=390,
        height=630
    )
    card.place(relx=0.5, rely=0.5, anchor="center")
    card.pack_propagate(False)

    tk.Label(
        card,
        text="▣  ExamMate",
        font=("Arial", 23, "bold"),
        fg="#2864D9",
        bg="white"
    ).pack(pady=(25, 5))

    tk.Label(
        card,
        text=title,
        font=("Arial", 16, "bold"),
        bg="white",
        fg="#263238"
    ).pack(pady=5)

    tk.Label(
        card,
        text=subtitle,
        font=("Arial", 10),
        bg="white",
        fg="#777777"
    ).pack(pady=(0, 18))

    return card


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
    entry.pack(fill="x", padx=35, ipady=6, pady=(0, 8))

    return entry


# REGISTRATION PAGE
def show_register():

    card = create_card(
        "Student Registration",
        "Create your ExamMate account",
        570
    )

    global name_entry, email_entry
    global semester_box, department_entry
    global password_entry

    name_entry = add_field(card, "Full Name")

    email_entry = add_field(card, "Email")

    tk.Label(
        card,
        text="Semester",
        font=("Arial", 10, "bold"),
        bg="white"
    ).pack(anchor="w", padx=35, pady=(5, 4))

    semester_box = ttk.Combobox(
        card,
        values=[
            "Semester 1", "Semester 2",
            "Semester 3", "Semester 4",
            "Semester 5", "Semester 6"
        ],
        state="readonly",
        font=("Arial", 10)
    )
    semester_box.set("Select semester")
    semester_box.pack(fill="x", padx=35, ipady=5, pady=(0, 8))

    department_entry = add_field(card, "Department")

    password_entry = add_field(
        card, "Create Password", show="*"
    )

    tk.Button(
        card,
        text="Create Account",
        command=register_student,
        bg="#2864E8",
        fg="white",
        font=("Arial", 11),
        relief="flat",
        cursor="hand2"
    ).pack(fill="x", padx=35, ipady=7, pady=12)
    
    tk.Button(
        card,
        text="Already have an account? Login",
        command=show_login,
        bg="white",
        fg="#2864D9",
        relief="flat",
        cursor="hand2"
    ).pack()


# SAVE REGISTRATION
def register_student():

    name = name_entry.get().strip()
    email = email_entry.get().strip()
    semester = semester_box.get().strip()
    department = department_entry.get().strip()
    password = password_entry.get()

    if not all([name, email, department, password]):
        messagebox.showwarning(
            "Missing details",
            "Please fill in all fields."
        )
        return

    if semester == "Select semester":
        messagebox.showwarning(
            "Missing details",
            "Please select your semester."
        )
        return

    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        messagebox.showerror(
            "Invalid email",
            "Enter a valid email address."
        )
        return

    if len(password) < 6:
        messagebox.showerror(
            "Weak password",
            "Password must contain at least 6 characters."
        )
        return

    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    try:
        with sqlite3.connect(DB_NAME) as con:

            existing = con.execute(
                "SELECT password_hash FROM student_profiles WHERE email=?",
                (email,)
            ).fetchone()

            if existing:
                if existing[0] is not None:
                    messagebox.showerror(
                        "Already registered",
                        "This email is already registered."
                    )
                    return

                # Complete an older registration without a password
                con.execute("""
                    UPDATE student_profiles
                    SET full_name=?, semester=?, department=?,
                        password_salt=?, password_hash=?
                    WHERE email=?
                """, (
                    name, semester, department,
                    salt, password_hash, email
                ))

            else:
                con.execute("""
                    INSERT INTO student_profiles
                    (full_name, email, semester, department,
                     password_salt, password_hash)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    name, email, semester, department,
                    salt, password_hash
                ))

        messagebox.showinfo(
            "Success",
            "Registration completed successfully!"
        )

        show_login()

    except sqlite3.Error as error:
        messagebox.showerror("Database Error", str(error))


# LOGIN PAGE
def show_login():

    card = create_card(
        "Student Login",
        "Login to your ExamMate account",
        390
    )

    global login_email, login_password

    login_email = add_field(card, "Email")

    login_password = add_field(
        card, "Password", show="*"
    )

    tk.Button(
        card,
        text="Login",
        command=login_student,
        bg="#2864E8",
        fg="white",
        font=("Arial", 11),
        relief="flat",
        cursor="hand2"
    ).pack(fill="x", padx=35, ipady=7, pady=15)

    tk.Button(
        card,
        text="New student? Create Account",
        command=show_register,
        bg="white",
        fg="#2864D9",
        relief="flat",
        cursor="hand2"
    ).pack()


# VERIFY LOGIN
def login_student():

    email = login_email.get().strip()
    password = login_password.get()

    if not email or not password:
        messagebox.showwarning(
            "Missing details",
            "Enter your email and password."
        )
        return

    with sqlite3.connect(DB_NAME) as con:
        student = con.execute("""
            SELECT full_name, password_salt, password_hash
            FROM student_profiles
            WHERE email=?
        """, (email,)).fetchone()

    if student is None or student[2] is None:
        messagebox.showerror(
            "Login Failed",
            "Account not found. Please register first."
        )
        return

    entered_hash = hash_password(password, student[1])

    if secrets.compare_digest(entered_hash, student[2]):
        messagebox.showinfo(
            "Login Successful",
            "Welcome to ExamMate!"
        )
        show_dashboard(student[0])
    else:
        messagebox.showerror(
            "Login Failed",
            "Incorrect password."
        )


# STUDENT DASHBOARD
def show_dashboard(student_name):

    card = create_card(
        "Student Dashboard",
        "Welcome, " + student_name,
        550
    )

    features = [
        "Previous Year Question Papers",
        "Upload Question Papers",
        "AI Smart Search",
        "AI Answer Generation",
        "Repeated Question Analysis",
        "AI Practice Test",
        "Personal Study and Bookmarks"
    ]

    for feature in features:
        tk.Button(
            card,
            text=feature,
            width=35,
            font=("Arial", 10),
            bg="#2864E8",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=lambda f=feature: messagebox.showinfo(
                "ExamMate", f + " module coming soon!"
            )
        ).pack(pady=5, padx=30, fill="x")

    tk.Button(
        card,
        text="Logout",
        command=show_login,
        bg="#D93636",
        fg="white",
        relief="flat",
        width=20
    ).pack(pady=15)


# START APPLICATION
setup_database()

root = tk.Tk()
root.title("ExamMate - Student Portal")
root.geometry("1030x650")
root.resizable(True, True)

show_register()

root.mainloop()
