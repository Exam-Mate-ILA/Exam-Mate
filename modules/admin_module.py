import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import re

DB_NAME = "exammate.db"

def setup_database():
    with sqlite3.connect(DB_NAME) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS student_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                semester TEXT NOT NULL,
                department TEXT NOT NULL
            )
        """)

def submit_details():
    name = name_entry.get().strip()
    email = email_entry.get().strip()
    semester = semester_box.get().strip()
    department = department_entry.get().strip()

    if not all([name, email, semester, department]):
        messagebox.showwarning("Missing details", "Please fill in all fields.")
        return

    if not re.match(r"^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", email):
        messagebox.showerror("Invalid email", "Enter a valid email address.")
        return

    try:
        with sqlite3.connect(DB_NAME) as con:
            con.execute("""
                INSERT INTO student_profiles
                (full_name, email, semester, department)
                VALUES (?, ?, ?, ?)
            """, (name, email, semester, department))
        messagebox.showinfo("ExamMate", "Student details saved successfully!")
        name_entry.delete(0, tk.END)
        email_entry.delete(0, tk.END)
        semester_box.set("Select semester")
        department_entry.delete(0, tk.END)
    except sqlite3.IntegrityError:
        messagebox.showerror("Already registered", "This email is already registered.")
    except sqlite3.Error as error:
        messagebox.showerror("Database error", str(error))

setup_database()

root = tk.Tk()
root.title("ExamMate - Student Registration")
root.geometry("1030x540")
root.resizable(False, False)

# Purple-blue background
tk.Frame(root, bg="#5B70E5").place(x=0, y=0, relwidth=0.5, relheight=1)
tk.Frame(root, bg="#7950A9").place(relx=0.5, y=0, relwidth=0.5, relheight=1)

# White form card
card = tk.Frame(root, bg="white", width=350, height=440)
card.place(relx=0.5, rely=0.5, anchor="center")
card.pack_propagate(False)

heading = tk.Frame(card, bg="white")
heading.pack(pady=(27, 4))
tk.Label(heading, text="▣", font=("Arial", 22, "bold"),
         fg="#2864D9", bg="white").pack(side="left", padx=(0, 9))
tk.Label(heading, text="ExamMate", font=("Arial", 20, "bold"),
         fg="#263238", bg="white").pack(side="left")
tk.Label(card, text="Student Registration", font=("Arial", 10),
         fg="#777777", bg="white").pack(pady=(0, 22))

def add_label(text):
    tk.Label(card, text=text, font=("Arial", 9, "bold"),
             fg="#30343B", bg="white").pack(anchor="w", padx=32, pady=(0, 5))

def add_entry():
    entry = tk.Entry(card, font=("Arial", 10), relief="solid", bd=1)
    entry.pack(fill="x", padx=32, ipady=6, pady=(0, 12))
    return entry

add_label("Full Name")
name_entry = add_entry()

add_label("Email")
email_entry = add_entry()

add_label("Semester")
semester_box = ttk.Combobox(
    card,
    values=["Semester 1", "Semester 2", "Semester 3",
            "Semester 4", "Semester 5", "Semester 6"],
    state="readonly",
    font=("Arial", 9)
)
semester_box.set("Select semester")
semester_box.pack(fill="x", padx=32, ipady=5, pady=(0, 12))

add_label("Department")
department_entry = add_entry()

tk.Button(card, text="Continue", command=submit_details,
          font=("Arial", 10), bg="#2864E8", fg="white",
          activebackground="#1F55C8", activeforeground="white",
          relief="flat", cursor="hand2").pack(
              fill="x", padx=32, ipady=6, pady=(0, 22)
          )

root.mainloop()
