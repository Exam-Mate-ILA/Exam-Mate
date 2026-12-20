
import tkinter as tk
from database import create_table

from admin_module import (
    setup_database,
    show_admin_login
)

from user_module import (
    setup_student_database,
    show_student_login
)


# ================= WELCOME PAGE =================

def show_welcome_page(root):

    for widget in root.winfo_children():
        widget.destroy()

    root.configure(bg="#7950A9")

    card = tk.Frame(
        root,
        bg="white",
        width=500,
        height=430
    )

    card.place(relx=0.5, rely=0.5, anchor="center")
    card.pack_propagate(False)

    tk.Label(
        card,
        text="▣  ExamMate",
        font=("Arial", 28, "bold"),
        fg="#2864D9",
        bg="white"
    ).pack(pady=(45, 15))

    tk.Label(
        card,
        text="Welcome to Exam-Mate",
        font=("Arial", 20, "bold"),
        fg="#263238",
        bg="white"
    ).pack(pady=10)

    tk.Label(
        card,
        text="Choose how you want to continue",
        font=("Arial", 11),
        fg="#777777",
        bg="white"
    ).pack(pady=10)

    tk.Button(
        card,
        text="ADMIN LOGIN",
        command=lambda: show_admin_login(
            root,
            lambda: show_welcome_page(root)
        ),
        bg="#7950A9",
        fg="white",
        font=("Arial", 12, "bold"),
        relief="flat",
        cursor="hand2"
    ).pack(fill="x", padx=65, ipady=12, pady=(25, 12))

    tk.Button(
        card,
        text="STUDENT LOGIN",
        command=lambda: show_student_login(
            root,
            lambda: show_welcome_page(root)
        ),
        bg="#2864E8",
        fg="white",
        font=("Arial", 12, "bold"),
        relief="flat",
        cursor="hand2"
    ).pack(fill="x", padx=65, ipady=12, pady=10)


# ================= MAIN APPLICATION =================

def main():

    create_table()
    setup_database()
    setup_student_database()

    root = tk.Tk()
    root.title("Exam-Mate Application")
    root.geometry("1030x650")
    root.minsize(800, 550)
    root.resizable(True, True)

    show_welcome_page(root)

    root.mainloop()


if __name__ == "__main__":
    main()
