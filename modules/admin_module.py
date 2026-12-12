import hashlib
import os
import secrets
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exammate.db")


def connect():
    db = sqlite3.connect(DB_NAME)
    db.row_factory = sqlite3.Row
    return db


def prepare_database():
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                username TEXT NOT NULL UNIQUE,
                salt TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'student'
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS papers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                department TEXT, semester TEXT, subject TEXT, exam_year TEXT,
                file_path TEXT, extracted_text TEXT, uploaded_by INTEGER,
                status TEXT NOT NULL DEFAULT 'Pending'
            )
        """)
        user_cols = {r["name"] for r in db.execute("PRAGMA table_info(users)")}
        if "active" not in user_cols:
            db.execute("ALTER TABLE users ADD COLUMN active INTEGER NOT NULL DEFAULT 1")


def password_hash(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt), 200_000
    ).hex()


class AdminDashboard:
    def __init__(self, root, user):
        self.user = user
        prepare_database()
        self.win = tk.Toplevel(root)
        self.win.title("ExamMate - Admin and Teacher Management")
        self.win.geometry("1050x680")
        self.win.configure(bg="#F2F5FA")

        header = tk.Frame(self.win, bg="#172B4D", height=85)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="EXAMMATE", bg="#172B4D", fg="white",
                 font=("Arial", 20, "bold")).pack(anchor="w", padx=22, pady=(12, 0))
        tk.Label(header, text=f"Admin Management  |  Welcome, {user.get('full_name', 'Admin')}",
                 bg="#172B4D", fg="#DCE6F5", font=("Arial", 10)).pack(anchor="w", padx=23)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", rowheight=28, font=("Arial", 9))
        style.configure("Treeview.Heading", font=("Arial", 9, "bold"))

        tabs = ttk.Notebook(self.win)
        tabs.pack(fill="both", expand=True, padx=18, pady=18)
        self.user_tab = tk.Frame(tabs, bg="#F2F5FA")
        self.paper_tab = tk.Frame(tabs, bg="#F2F5FA")
        tabs.add(self.user_tab, text="  Users & Teachers  ")
        tabs.add(self.paper_tab, text="  Paper Approval  ")
        self.build_users()
        self.build_papers()
        self.refresh_users()
        self.refresh_papers()

    def button(self, parent, text, command, color):
        tk.Button(parent, text=text, command=command, bg=color, fg="white",
                  activebackground=color, activeforeground="white",
                  relief="flat", font=("Arial", 9, "bold"),
                  padx=11, pady=8, cursor="hand2").pack(side="left", padx=(0, 8))

    def make_table(self, parent, columns, headings, widths):
        frame = tk.Frame(parent, bg="white")
        frame.pack(fill="both", expand=True, padx=15, pady=12)
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        for col, heading, width in zip(columns, headings, widths):
            tree.heading(col, text=heading)
            tree.column(col, width=width, anchor="center")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        return tree

    def build_users(self):
        tk.Label(self.user_tab, text="Manage Students and Teachers",
                 bg="#F2F5FA", fg="#172B4D",
                 font=("Arial", 16, "bold")).pack(anchor="w", padx=15, pady=(15, 8))
        bar = tk.Frame(self.user_tab, bg="#F2F5FA")
        bar.pack(fill="x", padx=15)
        self.button(bar, "Add Teacher", self.add_teacher, "#2563A6")
        self.button(bar, "Change Role", self.change_role, "#6651A3")
        self.button(bar, "Activate / Deactivate", self.toggle_active, "#B36A20")
        self.button(bar, "Refresh", self.refresh_users, "#3B6B62")
        self.users = self.make_table(
            self.user_tab, ("id", "name", "username", "role", "status"),
            ("ID", "Full Name", "Username", "Role", "Account Status"),
            (55, 250, 210, 120, 140)
        )

    def build_papers(self):
        tk.Label(self.paper_tab, text="Review Uploaded Question Papers",
                 bg="#F2F5FA", fg="#172B4D",
                 font=("Arial", 16, "bold")).pack(anchor="w", padx=15, pady=(15, 8))
        bar = tk.Frame(self.paper_tab, bg="#F2F5FA")
        bar.pack(fill="x", padx=15)
        self.button(bar, "Approve Selected", self.approve, "#278052")
        self.button(bar, "Reject Selected", self.reject, "#B54747")
        self.button(bar, "Delete Record", self.delete_paper, "#7B3548")
        self.button(bar, "Refresh", self.refresh_papers, "#3B6B62")
        self.papers = self.make_table(
            self.paper_tab, ("id", "title", "subject", "semester", "year", "status"),
            ("ID", "Paper Title", "Subject", "Semester", "Year", "Status"),
            (45, 245, 175, 90, 80, 100)
        )

    def selected_id(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Select a record", "Please select a row first.")
            return None
        return int(tree.item(selected[0], "values")[0])

    def refresh_users(self):
        for item in self.users.get_children():
            self.users.delete(item)
        with connect() as db:
            rows = db.execute(
                "SELECT id, full_name, username, role, active FROM users ORDER BY id DESC"
            ).fetchall()
        for r in rows:
            self.users.insert("", "end", values=(
                r["id"], r["full_name"], r["username"], r["role"],
                "Active" if r["active"] else "Inactive"
            ))

    def add_teacher(self):
        win = tk.Toplevel(self.win)
        win.title("Add Teacher")
        win.geometry("360x300")
        win.configure(bg="#F2F5FA")
        win.transient(self.win)
        win.grab_set()
        tk.Label(win, text="Create Teacher Account", bg="#F2F5FA",
                 font=("Arial", 14, "bold")).pack(pady=15)
        entries = {}
        for label in ("Full Name", "Username", "Password"):
            tk.Label(win, text=label, bg="#F2F5FA").pack(anchor="w", padx=30)
            ent = tk.Entry(win, width=35, show="*" if label == "Password" else "")
            ent.pack(padx=30, pady=(2, 9))
            entries[label] = ent

        def save():
            name = entries["Full Name"].get().strip()
            username = entries["Username"].get().strip()
            password = entries["Password"].get()
            if not name or not username or not password:
                messagebox.showerror("Missing details", "Fill in all fields.", parent=win)
                return
            if len(password) < 8:
                messagebox.showerror("Password", "Use at least 8 characters.", parent=win)
                return
            salt = secrets.token_hex(16)
            try:
                with connect() as db:
                    db.execute("""INSERT INTO users
                        (full_name, username, salt, password_hash, role, active)
                        VALUES (?, ?, ?, ?, 'teacher', 1)""",
                        (name, username, salt, password_hash(password, salt)))
                messagebox.showinfo("Success", "Teacher account created.", parent=win)
                win.destroy()
                self.refresh_users()
            except sqlite3.IntegrityError:
                messagebox.showerror("Username", "That username already exists.", parent=win)
            except sqlite3.Error as e:
                messagebox.showerror("Database error", str(e), parent=win)

        tk.Button(win, text="Create Teacher", command=save, bg="#2563A6",
                  fg="white", relief="flat", padx=15, pady=8).pack(pady=8)

    def change_role(self):
        uid = self.selected_id(self.users)
        if uid is None:
            return
        if uid == self.user.get("id"):
            messagebox.showwarning("Not allowed", "You cannot change your own role.")
            return
        with connect() as db:
            row = db.execute("SELECT username, role FROM users WHERE id=?", (uid,)).fetchone()
        if not row:
            return
        win = tk.Toplevel(self.win)
        win.title("Change Role")
        win.geometry("300x170")
        win.configure(bg="#F2F5FA")
        tk.Label(win, text=f"Role for {row['username']}", bg="#F2F5FA",
                 font=("Arial", 11, "bold")).pack(pady=15)
        role = tk.StringVar(value=row["role"])
        ttk.Combobox(win, textvariable=role, values=("student", "teacher", "admin"),
                     state="readonly").pack(pady=5)

        def save():
            with connect() as db:
                db.execute("UPDATE users SET role=? WHERE id=?", (role.get(), uid))
            win.destroy()
            self.refresh_users()
            messagebox.showinfo("Updated", "User role updated.")
        tk.Button(win, text="Save", command=save, bg="#6651A3",
                  fg="white", relief="flat", padx=18, pady=7).pack(pady=10)

    def toggle_active(self):
        uid = self.selected_id(self.users)
        if uid is None:
            return
        if uid == self.user.get("id"):
            messagebox.showwarning("Not allowed", "You cannot deactivate your own account.")
            return
        with connect() as db:
            row = db.execute("SELECT active FROM users WHERE id=?", (uid,)).fetchone()
            if row is None:
                return
            new_value = 0 if row["active"] else 1
            db.execute("UPDATE users SET active=? WHERE id=?", (new_value, uid))
        self.refresh_users()
        messagebox.showinfo("Updated", "Account status changed.")

    def refresh_papers(self):
        for item in self.papers.get_children():
            self.papers.delete(item)
        with connect() as db:
            rows = db.execute("""SELECT id, title, subject, semester, exam_year, status
                                 FROM papers ORDER BY id DESC""").fetchall()
        for r in rows:
            self.papers.insert("", "end", values=(
                r["id"], r["title"], r["subject"], r["semester"],
                r["exam_year"], r["status"]
            ))

    def set_status(self, status):
        pid = self.selected_id(self.papers)
        if pid is None:
            return
        with connect() as db:
            db.execute("UPDATE papers SET status=? WHERE id=?", (status, pid))
        self.refresh_papers()
        messagebox.showinfo("Updated", f"Paper status changed to {status}.")

    def approve(self):
        self.set_status("Approved")

    def reject(self):
        self.set_status("Rejected")

    def delete_paper(self):
        pid = self.selected_id(self.papers)
        if pid is None:
            return
        if not messagebox.askyesno(
            "Confirm", "Delete this paper record? The PDF file will remain on disk."
        ):
            return
        with connect() as db:
            db.execute("DELETE FROM papers WHERE id=?", (pid,))
        self.refresh_papers()
        messagebox.showinfo("Deleted", "Paper record deleted.")


def open_admin_dashboard(root, current_user):
    """Call this after login; only an admin can open the admin dashboard."""
    if not isinstance(current_user, dict) or current_user.get("role") != "admin":
        messagebox.showerror("Access denied", "Only an admin can open this module.")
        return
    return AdminDashboard(root, current_user)


if __name__ == "__main__":
    prepare_database()
    with connect() as db:
        admin = db.execute("SELECT id FROM users WHERE role='admin' LIMIT 1").fetchone()
        if admin is None:
            salt = secrets.token_hex(16)
            db.execute("""INSERT INTO users
                (full_name, username, salt, password_hash, role, active)
                VALUES (?, ?, ?, ?, 'admin', 1)""",
                ("Demo Administrator", "admin", salt, password_hash("Admin@123", salt)))
            admin_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        else:
            admin_id = admin["id"]

    root = tk.Tk()
    root.withdraw()
    demo_user = {"id": admin_id, "full_name": "Demo Administrator",
                 "username": "admin", "role": "admin"}
    open_admin_dashboard(root, demo_user)
    root.mainloop()