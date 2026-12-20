
import tkinter as tk
from tkinter import ttk, messagebox
import hashlib
import secrets
import sqlite3

from database import connect_db


# ==================================================
# COLORS
# ==================================================

BG_COLOR = "#7651A8"
CARD_COLOR = "#FFFFFF"
PRIMARY_COLOR = "#3478E5"
TEXT_COLOR = "#263238"
MUTED_COLOR = "#777777"
DANGER_COLOR = "#DC3545"


# ==================================================
# DATABASE SETUP
# ==================================================

def setup_student_database():

    connection = connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS student_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                semester TEXT NOT NULL,
                department TEXT NOT NULL,
                password_salt TEXT NOT NULL,
                password_hash TEXT NOT NULL
            )
        """)

        connection.commit()

    finally:
        connection.close()


# ==================================================
# PASSWORD SECURITY
# ==================================================

def hash_password(password, salt=None):

    if salt is None:
        salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        200000
    ).hex()

    return salt, password_hash


def verify_password(password, salt, stored_hash):

    _, entered_hash = hash_password(password, salt)

    return secrets.compare_digest(
        entered_hash,
        stored_hash
    )


# ==================================================
# COMMON PAGE FUNCTIONS
# ==================================================

def clear_window(parent):

    for widget in parent.winfo_children():
        widget.destroy()



def create_card(parent, scrollable=False):

    clear_window(parent)

    parent.configure(bg=BG_COLOR)
    parent.title("ExamMate | Student Portal")
    parent.geometry("1000x700")
    parent.minsize(650, 500)

    if scrollable:

        container = tk.Frame(parent, bg=BG_COLOR)
        container.pack(fill="both", expand=True)

        canvas = tk.Canvas(
            container,
            bg=BG_COLOR,
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=canvas.yview
        )

        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        card = tk.Frame(
            canvas,
            bg=CARD_COLOR,
            padx=40,
            pady=30
        )

        window_id = canvas.create_window(
            (0, 20),
            window=card,
            anchor="n",
            width=510
        )

        def update_layout(event):

            width = min(510, max(300, event.width - 40))

            canvas.coords(
                window_id,
                event.width / 2,
                20
            )

            canvas.itemconfigure(
                window_id,
                width=width
            )

            canvas.configure(
                scrollregion=canvas.bbox("all")
            )

        card.bind(
            "<Configure>",
            lambda event: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas.bind("<Configure>", update_layout)

        return card

    else:

        container = tk.Frame(parent, bg=BG_COLOR)
        container.pack(fill="both", expand=True)

        card = tk.Frame(
            container,
            bg=CARD_COLOR,
            padx=40,
            pady=30
        )

        card.place(
            relx=0.5,
            rely=0.5,
            anchor="center",
            width=510,
            height=570
        )

        return card



def create_heading(card, heading):

    tk.Label(
        card,
        text="▣  ExamMate",
        font=("Arial", 27, "bold"),
        bg=CARD_COLOR,
        fg=PRIMARY_COLOR
    ).pack(pady=(5, 15))

    tk.Label(
        card,
        text=heading,
        font=("Arial", 21, "bold"),
        bg=CARD_COLOR,
        fg=TEXT_COLOR
    ).pack(pady=(0, 20))


def create_entry(card, label, show=None):

    tk.Label(
        card,
        text=label,
        font=("Arial", 10, "bold"),
        bg=CARD_COLOR,
        fg=TEXT_COLOR
    ).pack(anchor="w", pady=(8, 5))

    entry = tk.Entry(
        card,
        font=("Arial", 11),
        relief="solid",
        bd=1,
        show=show
    )

    entry.pack(
        fill="x",
        ipady=9
    )

    return entry


def create_button(parent, text, command, color=PRIMARY_COLOR):

    return tk.Button(
        parent,
        text=text,
        font=("Arial", 11, "bold"),
        bg=color,
        fg="white",
        activebackground=color,
        activeforeground="white",
        relief="flat",
        cursor="hand2",
        command=command
    )


# ==================================================
# STUDENT REGISTRATION
# ==================================================

def show_student_register(parent, on_back=None):

    setup_student_database()

    card = create_card(parent)

    create_heading(card, "Student Registration")

    # Full Name

    name_entry = create_entry(
        card,
        "Full Name"
    )

    # Email

    email_entry = create_entry(
        card,
        "Email Address"
    )

    # Semester

    tk.Label(
        card,
        text="Semester",
        font=("Arial", 10, "bold"),
        bg=CARD_COLOR,
        fg=TEXT_COLOR
    ).pack(anchor="w", pady=(8, 5))

    semester_box = ttk.Combobox(
        card,
        values=[
            "1", "2", "3", "4",
            "5", "6", "7", "8"
        ],
        state="readonly",
        font=("Arial", 11)
    )

    semester_box.pack(
        fill="x",
        ipady=5
    )

    # Department

    department_entry = create_entry(
        card,
        "Department"
    )

    # Password

    password_entry = create_entry(
        card,
        "Password",
        show="*"
    )

    # Confirm Password

    confirm_entry = create_entry(
        card,
        "Confirm Password",
        show="*"
    )

    # Registration Function

    def register_student():

        full_name = name_entry.get().strip()
        email = email_entry.get().strip().lower()
        semester = semester_box.get().strip()
        department = department_entry.get().strip()
        password = password_entry.get()
        confirm_password = confirm_entry.get()

        if not all([
            full_name,
            email,
            semester,
            department,
            password,
            confirm_password
        ]):

            messagebox.showwarning(
                "Missing Information",
                "Please fill in all fields."
            )

            return

        if "@" not in email or "." not in email:

            messagebox.showwarning(
                "Invalid Email",
                "Please enter a valid email address."
            )

            return

        if len(password) < 6:

            messagebox.showwarning(
                "Weak Password",
                "Password must contain at least 6 characters."
            )

            return

        if password != confirm_password:

            messagebox.showerror(
                "Password Error",
                "Passwords do not match."
            )

            return

        salt, password_hash = hash_password(password)

        connection = connect_db()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO student_profiles (
                    full_name,
                    email,
                    semester,
                    department,
                    password_salt,
                    password_hash
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                full_name,
                email,
                semester,
                department,
                salt,
                password_hash
            ))

            connection.commit()

            messagebox.showinfo(
                "Registration Successful",
                "Your student account has been created!"
            )

            show_student_login(parent, on_back)

        except sqlite3.IntegrityError:

            messagebox.showerror(
                "Registration Failed",
                "This email is already registered."
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            connection.close()

    # Register Button

    create_button(
        card,
        "Register",
        register_student
    ).pack(
        fill="x",
        pady=(20, 10),
        ipady=10
    )

    # Login Navigation

    tk.Button(
        card,
        text="Already have an account? Login",
        font=("Arial", 10),
        bg=CARD_COLOR,
        fg=PRIMARY_COLOR,
        relief="flat",
        cursor="hand2",
        command=lambda: show_student_login(parent, on_back)
    ).pack(pady=5)

    # Back Button

    if on_back:

        tk.Button(
            card,
            text="Back",
            font=("Arial", 10),
            bg=CARD_COLOR,
            fg=MUTED_COLOR,
            relief="flat",
            cursor="hand2",
            command=on_back
        ).pack(pady=5)


# ==================================================
# STUDENT LOGIN
# ==================================================

def show_student_login(parent, on_back=None):

    setup_student_database()

    card = create_card(parent)

    create_heading(card, "Student Login")

    tk.Label(
        card,
        text="Welcome back! Login to continue learning.",
        font=("Arial", 10),
        bg=CARD_COLOR,
        fg=MUTED_COLOR
    ).pack(pady=(0, 15))

    email_entry = create_entry(
        card,
        "Email Address"
    )

    password_entry = create_entry(
        card,
        "Password",
        show="*"
    )

    # Login Function

    def login_student():

        email = email_entry.get().strip().lower()
        password = password_entry.get()

        if not email or not password:

            messagebox.showwarning(
                "Missing Information",
                "Please enter your email and password."
            )

            return

        connection = connect_db()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    id,
                    full_name,
                    email,
                    semester,
                    department,
                    password_salt,
                    password_hash
                FROM student_profiles
                WHERE email = ?
            """, (email,))

            student = cursor.fetchone()

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

            return

        finally:
            connection.close()

        if student is None:

            messagebox.showerror(
                "Login Failed",
                "Student account not found."
            )

            return

        student_id = student[0]
        student_name = student[1]
        salt = student[5]
        stored_hash = student[6]

        if verify_password(
            password,
            salt,
            stored_hash
        ):

            messagebox.showinfo(
                "Login Successful",
                f"Welcome, {student_name}!"
            )

            # Open the Student Workspace

            try:

                from modules.upload_module import show_upload_page

                show_upload_page(
                    parent,
                    student_name,
                    logout_callback=on_back
                )

            except Exception as error:

                messagebox.showerror(
                    "Module Error",
                    f"Unable to open Student Workspace:\n{error}"
                )

        else:

            messagebox.showerror(
                "Login Failed",
                "Incorrect password. Please try again."
            )

    # Login Button

    create_button(
        card,
        "Login",
        login_student
    ).pack(
        fill="x",
        pady=(25, 12),
        ipady=12
    )

    # Registration Navigation

    tk.Button(
        card,
        text="Don't have an account? Register",
        font=("Arial", 10),
        bg=CARD_COLOR,
        fg=PRIMARY_COLOR,
        relief="flat",
        cursor="hand2",
        command=lambda: show_student_register(parent, on_back)
    ).pack(pady=8)

    # Back Button

    if on_back:

        tk.Button(
            card,
            text="Back to Welcome Page",
            font=("Arial", 10),
            bg=CARD_COLOR,
            fg=MUTED_COLOR,
            relief="flat",
            cursor="hand2",
            command=on_back
        ).pack(pady=5)


# ==================================================
# STUDENT DASHBOARD
# ==================================================

def show_student_dashboard(
    parent,
    student_id,
    student_name,
    on_back=None
):

    clear_window(parent)

    parent.configure(bg=BG_COLOR)
    parent.title("ExamMate | Student Dashboard")

    card = tk.Frame(
        parent,
        bg=CARD_COLOR,
        padx=40,
        pady=40
    )

    card.place(
        relx=0.5,
        rely=0.5,
        anchor="center",
        width=510,
        height=570
    )

    tk.Label(
        card,
        text="▣  ExamMate",
        font=("Arial", 27, "bold"),
        bg=CARD_COLOR,
        fg=PRIMARY_COLOR
    ).pack(pady=(10, 20))

    tk.Label(
        card,
        text="Student Dashboard",
        font=("Arial", 21, "bold"),
        bg=CARD_COLOR,
        fg=TEXT_COLOR
    ).pack(pady=10)

    tk.Label(
        card,
        text=f"Welcome, {student_name}",
        font=("Arial", 12),
        bg=CARD_COLOR,
        fg=MUTED_COLOR
    ).pack(pady=10)

    tk.Label(
        card,
        text="You are logged in as a Student.",
        font=("Arial", 12),
        bg=CARD_COLOR,
        fg=TEXT_COLOR
    ).pack(pady=15)

    tk.Label(
        card,
        text=f"Student ID: {student_id}",
        font=("Arial", 11),
        bg=CARD_COLOR,
        fg=MUTED_COLOR
    ).pack(pady=10)

    tk.Label(
        card,
        text="Your ExamMate learning space is ready!",
        font=("Arial", 11),
        bg=CARD_COLOR,
        fg=MUTED_COLOR
    ).pack(pady=15)

    def logout():

        confirm = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        )

        if confirm and on_back:
            on_back()

    create_button(
        card,
        "Logout",
        logout,
        DANGER_COLOR
    ).pack(
        fill="x",
        pady=20,
        ipady=12
    )
