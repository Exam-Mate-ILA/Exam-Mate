import tkinter as tk
from tkinter import messagebox
import sqlite3
import hashlib

DB_NAME = "exammate.db"


# DATABASE CONNECTION
def connect_db():
    return sqlite3.connect(DB_NAME)


# CREATE STUDENT TABLE
def create_table():
    with connect_db() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                email TEXT UNIQUE,
                semester TEXT,
                department TEXT,
                username TEXT UNIQUE,
                password TEXT
            )
        """)


# CLEAR SCREEN
def clear_screen():
    for widget in root.winfo_children():
        widget.destroy()


# REGISTRATION PAGE
def show_register():
    clear_screen()

    tk.Label(
        root, text="ExamMate",
        font=("Arial", 24, "bold"),
        fg="blue"
    ).pack(pady=15)

    tk.Label(
        root, text="Student Registration",
        font=("Arial", 16, "bold")
    ).pack(pady=10)

    global name, email, semester
    global department, username, password

    tk.Label(root, text="Full Name").pack()
    name = tk.Entry(root, width=30)
    name.pack(pady=5)

    tk.Label(root, text="Email").pack()
    email = tk.Entry(root, width=30)
    email.pack(pady=5)

    tk.Label(root, text="Semester").pack()
    semester = tk.StringVar()
    semester.set("Select Semester")

    tk.OptionMenu(
        root, semester,
        "Semester 1", "Semester 2",
        "Semester 3", "Semester 4",
        "Semester 5", "Semester 6"
    ).pack(pady=5)

    tk.Label(root, text="Department").pack()
    department = tk.Entry(root, width=30)
    department.pack(pady=5)

    tk.Label(root, text="Username").pack()
    username = tk.Entry(root, width=30)
    username.pack(pady=5)

    tk.Label(root, text="Password").pack()
    password = tk.Entry(root, width=30, show="*")
    password.pack(pady=5)

    tk.Button(
        root, text="Register",
        command=register,
        bg="blue", fg="white",
        width=20
    ).pack(pady=15)

    tk.Button(
        root,
        text="Already registered? Login",
        command=show_login
    ).pack()


# SAVE REGISTRATION DETAILS
def register():

    student_name = name.get().strip()
    student_email = email.get().strip()
    student_department = department.get().strip()
    student_username = username.get().strip()
    student_password = password.get()

    if not all([
        student_name,
        student_email,
        student_department,
        student_username,
        student_password
    ]) or semester.get() == "Select Semester":

        messagebox.showerror(
            "Error", "Please fill all fields"
        )
        return

    if len(student_password) < 6:
        messagebox.showerror(
            "Error",
            "Password must be at least 6 characters"
        )
        return

    hashed_password = hashlib.sha256(
        student_password.encode()
    ).hexdigest()

    try:
        with connect_db() as con:
            con.execute("""
                INSERT INTO students
                (name, email, semester, department,
                 username, password)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                student_name,
                student_email,
                semester.get(),
                student_department,
                student_username,
                hashed_password
            ))

        messagebox.showinfo(
            "Success",
            "Registration Successful!"
        )

        show_login()

    except sqlite3.IntegrityError:
        messagebox.showerror(
            "Error",
            "Email or username already exists"
        )


# LOGIN PAGE
def show_login():

    clear_screen()

    tk.Label(
        root, text="ExamMate",
        font=("Arial", 24, "bold"),
        fg="blue"
    ).pack(pady=25)

    tk.Label(
        root, text="Student Login",
        font=("Arial", 16, "bold")
    ).pack(pady=10)

    global login_username, login_password

    tk.Label(root, text="Username").pack()
    login_username = tk.Entry(root, width=30)
    login_username.pack(pady=5)

    tk.Label(root, text="Password").pack()
    login_password = tk.Entry(
        root, width=30, show="*"
    )
    login_password.pack(pady=5)

    tk.Button(
        root, text="Login",
        command=login,
        bg="blue", fg="white",
        width=20
    ).pack(pady=15)

    tk.Button(
        root,
        text="Create New Account",
        command=show_register
    ).pack()


# CHECK LOGIN DETAILS
def login():

    user = login_username.get().strip()
    pwd = hashlib.sha256(
        login_password.get().encode()
    ).hexdigest()

    if not user or not login_password.get():
        messagebox.showerror(
            "Error", "Enter username and password"
        )
        return

    with connect_db() as con:
        result = con.execute("""
            SELECT name FROM students
            WHERE username=? AND password=?
        """, (user, pwd)).fetchone()

    if result:

        messagebox.showinfo(
            "Login Successful",
            "Welcome to ExamMate!"
        )

        # OPEN NEW UPLOAD PAGE
        show_dashboard(result[0])

    else:
        messagebox.showerror(
            "Login Failed",
            "Invalid username or password"
        )


# NEW DASHBOARD CONNECTION
def show_dashboard(student_name):

    from modules.upload_module import show_upload_page

    show_upload_page(root, student_name, show_login)


# START APPLICATION
create_table()

root = tk.Tk()
root.title("ExamMate - Student Portal")

# Open application in full screen (maximized)
root.state("zoomed")

# Allow window resizing
root.resizable(True, True)

root.configure(bg="#EAF0FF")

show_register()

root.mainloop()
