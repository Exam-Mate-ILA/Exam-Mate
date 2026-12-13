
import tkinter as tk
from tkinter import messagebox
import sqlite3
import hashlib
import secrets

DB_NAME = "exammate.db"


# Create SQLite database and users table
def create_database():
    con = sqlite3.connect(DB_NAME)
    con.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            salt TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'student',
            active INTEGER DEFAULT 1
        )
    """)
    con.commit()
    con.close()


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode(),
        bytes.fromhex(salt), 100000
    ).hex()


# Student Registration
def register():
    name = name_entry.get().strip()
    username = reg_user.get().strip()
    password = reg_pass.get()
    confirm = confirm_pass.get()

    if not name or not username or not password or not confirm:
        messagebox.showerror("Error", "Fill all fields")
        return

    if password != confirm:
        messagebox.showerror("Error", "Passwords do not match")
        return

    if len(password) < 6:
        messagebox.showerror("Error", "Password must be at least 6 characters")
        return

    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    try:
        con = sqlite3.connect(DB_NAME)
        con.execute("""
            INSERT INTO users
            (full_name, username, salt, password_hash, role, active)
            VALUES (?, ?, ?, ?, 'student', 1)
        """, (name, username, salt, password_hash))
        con.commit()
        con.close()

        messagebox.showinfo("Success", "Registration Successful!")
        show_login()

    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Username already exists")


# Student Login
def login():
    username = login_user.get().strip()
    password = login_pass.get()

    con = sqlite3.connect(DB_NAME)
    con.row_factory = sqlite3.Row

    user = con.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,)
    ).fetchone()

    con.close()

    if user is None:
        messagebox.showerror("Error", "Invalid username or password")
        return

    if not user["active"]:
        messagebox.showerror("Error", "Account is inactive")
        return

    entered_hash = hash_password(password, user["salt"])

    if entered_hash == user["password_hash"]:
        messagebox.showinfo(
            "Welcome",
            "Welcome to ExamMate, " + user["full_name"]
        )
    else:
        messagebox.showerror("Error", "Invalid username or password")


# Clear the screen
def clear_screen():
    for widget in root.winfo_children():
        widget.destroy()


# Login Page
def show_login():
    global login_user, login_pass

    clear_screen()

    tk.Label(root, text="EXAMMATE",
             font=("Arial", 24, "bold"),
             fg="blue").pack(pady=20)

    tk.Label(root, text="Student Login",
             font=("Arial", 16, "bold")).pack(pady=10)

    tk.Label(root, text="Username").pack()
    login_user = tk.Entry(root, width=30)
    login_user.pack(pady=5)

    tk.Label(root, text="Password").pack()
    login_pass = tk.Entry(root, width=30, show="*")
    login_pass.pack(pady=5)

    tk.Button(root, text="Login",
              command=login, width=20,
              bg="blue", fg="white").pack(pady=15)

    tk.Button(root, text="Create New Account",
              command=show_register).pack()


# Registration Page
def show_register():
    global name_entry, reg_user, reg_pass, confirm_pass

    clear_screen()

    tk.Label(root, text="EXAMMATE",
             font=("Arial", 24, "bold"),
             fg="blue").pack(pady=15)

    tk.Label(root, text="Student Registration",
             font=("Arial", 16, "bold")).pack(pady=10)

    tk.Label(root, text="Full Name").pack()
    name_entry = tk.Entry(root, width=30)
    name_entry.pack(pady=5)

    tk.Label(root, text="Username").pack()
    reg_user = tk.Entry(root, width=30)
    reg_user.pack(pady=5)

    tk.Label(root, text="Password").pack()
    reg_pass = tk.Entry(root, width=30, show="*")
    reg_pass.pack(pady=5)

    tk.Label(root, text="Confirm Password").pack()
    confirm_pass = tk.Entry(root, width=30, show="*")
    confirm_pass.pack(pady=5)

    tk.Button(root, text="Register",
              command=register, width=20,
              bg="green", fg="white").pack(pady=15)

    tk.Button(root, text="Back to Login",
              command=show_login).pack()


# Start Application
create_database()

root = tk.Tk()
root.title("ExamMate - User Module")
root.geometry("420x480")
root.resizable(False, False)

show_login()

root.mainloop()
