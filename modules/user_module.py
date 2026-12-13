
import tkinter as tk
from tkinter import messagebox
import sqlite3
import hashlib

# Database connection
def connect_db():
    return sqlite3.connect("exammate.db")


# Create student table
def create_table():
    con = connect_db()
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
    con.commit()
    con.close()


def clear_screen():
    for widget in root.winfo_children():
        widget.destroy()


# Registration page
def show_register():
    clear_screen()

    tk.Label(root, text="ExamMate",
             font=("Arial", 24, "bold"),
             fg="blue").pack(pady=15)

    tk.Label(root, text="Student Registration",
             font=("Arial", 16, "bold")).pack(pady=10)

    global name, email, semester, department, username, password

    tk.Label(root, text="Full Name").pack()
    name = tk.Entry(root, width=30)
    name.pack(pady=5)

    tk.Label(root, text="Email").pack()
    email = tk.Entry(root, width=30)
    email.pack(pady=5)

    tk.Label(root, text="Semester").pack()
    semester = tk.StringVar()
    semester.set("Select Semester")

    tk.OptionMenu(root, semester,
                  "Semester 1", "Semester 2",
                  "Semester 3", "Semester 4",
                  "Semester 5", "Semester 6").pack(pady=5)

    tk.Label(root, text="Department").pack()
    department = tk.Entry(root, width=30)
    department.pack(pady=5)

    tk.Label(root, text="Username").pack()
    username = tk.Entry(root, width=30)
    username.pack(pady=5)

    tk.Label(root, text="Password").pack()
    password = tk.Entry(root, width=30, show="*")
    password.pack(pady=5)

    tk.Button(root, text="Register",
              command=register,
              bg="blue", fg="white",
              width=20).pack(pady=15)

    tk.Button(root, text="Already registered? Login",
              command=show_login).pack()


# Save registration details
def register():
    if not all([
        name.get().strip(),
        email.get().strip(),
        department.get().strip(),
        username.get().strip(),
        password.get()
    ]) or semester.get() == "Select Semester":
        messagebox.showerror("Error", "Please fill all fields")
        return

    if len(password.get()) < 6:
        messagebox.showerror("Error", "Password must be at least 6 characters")
        return

    hashed_password = hashlib.sha256(
        password.get().encode()
    ).hexdigest()

    try:
        con = connect_db()
        con.execute("""
            INSERT INTO students
            (name, email, semester, department, username, password)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            name.get().strip(),
            email.get().strip(),
            semester.get(),
            department.get().strip(),
            username.get().strip(),
            hashed_password
        ))

        con.commit()
        con.close()

        messagebox.showinfo("Success", "Registration Successful!")
        show_login()

    except sqlite3.IntegrityError:
        messagebox.showerror(
            "Error", "Email or username already exists"
        )


# Login page
def show_login():
    clear_screen()

    tk.Label(root, text="ExamMate",
             font=("Arial", 24, "bold"),
             fg="blue").pack(pady=25)

    tk.Label(root, text="Student Login",
             font=("Arial", 16, "bold")).pack(pady=10)

    global login_username, login_password

    tk.Label(root, text="Username").pack()
    login_username = tk.Entry(root, width=30)
    login_username.pack(pady=5)

    tk.Label(root, text="Password").pack()
    login_password = tk.Entry(root, width=30, show="*")
    login_password.pack(pady=5)

    tk.Button(root, text="Login",
              command=login,
              bg="blue", fg="white",
              width=20).pack(pady=15)

    tk.Button(root, text="Create New Account",
              command=show_register).pack()


# Check login details
def login():
    user = login_username.get().strip()
    pwd = hashlib.sha256(
        login_password.get().encode()
    ).hexdigest()

    con = connect_db()

    result = con.execute("""
        SELECT name FROM students
        WHERE username=? AND password=?
    """, (user, pwd)).fetchone()

    con.close()

    if result:
        show_dashboard(result[0])
    else:
        messagebox.showerror(
            "Login Failed", "Invalid username or password"
        )


# Student dashboard
def show_dashboard(student_name):
    clear_screen()

    tk.Label(root, text="ExamMate",
             font=("Arial", 26, "bold"),
             fg="blue").pack(pady=20)

    tk.Label(root, text="Welcome, " + student_name,
             font=("Arial", 18, "bold")).pack(pady=10)

    tk.Label(root, text="Student Dashboard",
             font=("Arial", 15)).pack(pady=10)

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
            root,
            text=feature,
            width=35,
            font=("Arial", 11),
            command=lambda f=feature:
            messagebox.showinfo(
                "ExamMate", f + " - Coming Soon!"
            )
        ).pack(pady=5)

    tk.Button(root, text="Logout",
              command=show_login,
              bg="red", fg="white",
              width=20).pack(pady=20)


# Start application
create_table()

root = tk.Tk()
root.title("ExamMate - Student Portal")
root.geometry("500x650")
root.resizable(False, False)
root.configure(bg="#EAF0FF")

show_register()

root.mainloop()
