
import tkinter as tk
from tkinter import messagebox
from database import connect_db
import hashlib
import secrets
import re


# ================= DATABASE SETUP =================

def setup_database():
    with connect_db() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_salt TEXT NOT NULL,
                password_hash TEXT NOT NULL
            )
        """)


# ================= PASSWORD HASHING =================

def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        200000
    ).hex()


# ================= CLEAR PAGE =================

def clear_screen(parent):
    for widget in parent.winfo_children():
        widget.destroy()


# ================= COMMON DESIGN =================

def create_card(parent, title, subtitle, height=450):

    clear_screen(parent)
    parent.configure(bg="#7950A9")

    card = tk.Frame(
        parent,
        bg="white",
        width=390,
        height=height
    )

    card.place(relx=0.5, rely=0.5, anchor="center")
    card.pack_propagate(False)

    tk.Label(
        card,
        text="▣  ExamMate",
        font=("Arial", 23, "bold"),
        fg="#2864D9",
        bg="white"
    ).pack(pady=(30, 10))

    tk.Label(
        card,
        text=title,
        font=("Arial", 17, "bold"),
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


# ================= INPUT FIELD =================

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
        ipady=6,
        pady=(0, 10)
    )

    return entry


# ================= ADMIN REGISTRATION =================

def show_admin_register(parent, on_back=None):

    card = create_card(
        parent,
        "Admin Registration",
        "Create your ExamMate admin account",
        520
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
            with connect_db() as con:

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
    ).pack(fill="x", padx=35, ipady=8, pady=15)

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


# ================= ADMIN LOGIN =================

def show_admin_login(parent, on_back=None):

    card = create_card(
        parent,
        "Admin Login",
        "Login to your ExamMate admin account",
        430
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
            with connect_db() as con:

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

            entered_hash = hash_password(password, admin[1])

            if secrets.compare_digest(entered_hash, admin[2]):

                messagebox.showinfo(
                    "Login Successful",
                    "Welcome to ExamMate Admin!"
                )

                show_admin_dashboard(parent, admin[0])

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
    ).pack(fill="x", padx=35, ipady=8, pady=15)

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


# ================= ADMIN DASHBOARD =================

def show_admin_dashboard(parent, admin_name):

    card = create_card(
        parent,
        "Admin Dashboard",
        "Welcome, " + admin_name,
        400
    )

    tk.Label(
        card,
        text="You are logged in as Admin.",
        font=("Arial", 11),
        bg="white",
        fg="#555555"
    ).pack(pady=20)

    tk.Button(
        card,
        text="Logout",
        command=lambda: show_admin_login(parent),
        bg="#D93636",
        fg="white",
        font=("Arial", 11),
        relief="flat",
        cursor="hand2"
    ).pack(fill="x", padx=35, ipady=8, pady=20)
