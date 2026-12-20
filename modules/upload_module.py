
import tkinter as tk
from tkinter import filedialog, messagebox
import os
import shutil
from datetime import datetime

from database import connect_db


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")

os.makedirs(UPLOAD_DIR, exist_ok=True)

BG_COLOR = "#F4F2FA"
SIDEBAR_COLOR = "#241B3A"
PRIMARY_COLOR = "#7651D5"
CARD_COLOR = "#FFFFFF"
TEXT_COLOR = "#282238"
MUTED_COLOR = "#77718A"


# --------------------------------------------------
# DATABASE SETUP
# --------------------------------------------------

def setup_upload_database():

    connection = connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS uploaded_files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_name TEXT NOT NULL,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                upload_date TEXT NOT NULL
            )
        """)

        connection.commit()

    finally:
        connection.close()


# --------------------------------------------------
# CLEAR WINDOW
# --------------------------------------------------

def clear_window(root):

    for widget in root.winfo_children():
        widget.destroy()


# --------------------------------------------------
# MAIN STUDENT WORKSPACE
# --------------------------------------------------

def show_upload_page(root, student_name, logout_callback=None):

    setup_upload_database()

    clear_window(root)

    root.title("Exam-Mate | Student Workspace")
    root.geometry("1100x700")
    root.minsize(1000, 650)

    try:
        root.state("zoomed")
    except tk.TclError:
        pass

    root.configure(bg=BG_COLOR)

    # --------------------------------------------------
    # MAIN LAYOUT
    # --------------------------------------------------

    main_container = tk.Frame(root, bg=BG_COLOR)
    main_container.pack(fill="both", expand=True)

    # --------------------------------------------------
    # SIDEBAR
    # --------------------------------------------------

    sidebar = tk.Frame(
        main_container,
        bg=SIDEBAR_COLOR,
        width=240
    )

    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    logo = tk.Label(
        sidebar,
        text="EXAM-MATE",
        font=("Arial", 21, "bold"),
        bg=SIDEBAR_COLOR,
        fg="white"
    )

    logo.pack(pady=(30, 5))

    logo_subtitle = tk.Label(
        sidebar,
        text="SMART LEARNING PLATFORM",
        font=("Arial", 8, "bold"),
        bg=SIDEBAR_COLOR,
        fg="#B9A9E8"
    )

    logo_subtitle.pack(pady=(0, 35))

    tk.Label(
        sidebar,
        text=f"Welcome, {student_name}",
        font=("Arial", 11, "bold"),
        bg=SIDEBAR_COLOR,
        fg="white",
        wraplength=200
    ).pack(pady=(0, 25), padx=10)

    # --------------------------------------------------
    # CONTENT AREA
    # --------------------------------------------------

    content = tk.Frame(
        main_container,
        bg=BG_COLOR
    )

    content.pack(
        side="right",
        fill="both",
        expand=True
    )

    # --------------------------------------------------
    # CONTENT HEADER
    # --------------------------------------------------

    header = tk.Frame(content, bg=BG_COLOR)
    header.pack(fill="x", padx=35, pady=(25, 10))

    tk.Label(
        header,
        text="Student Workspace",
        font=("Arial", 23, "bold"),
        bg=BG_COLOR,
        fg=TEXT_COLOR
    ).pack(anchor="w")

    tk.Label(
        header,
        text="Manage your study materials and learning activities.",
        font=("Arial", 10),
        bg=BG_COLOR,
        fg=MUTED_COLOR
    ).pack(anchor="w", pady=(5, 0))

    # --------------------------------------------------
    # PAGE AREA
    # --------------------------------------------------

    page_area = tk.Frame(content, bg=BG_COLOR)
    page_area.pack(
        fill="both",
        expand=True,
        padx=35,
        pady=20
    )

    # --------------------------------------------------
    # UPLOAD DATABASE FUNCTIONS
    # --------------------------------------------------

    def refresh_files():

        for widget in file_list_frame.winfo_children():
            widget.destroy()

        connection = connect_db()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT id, file_name, file_path, upload_date
                FROM uploaded_files
                WHERE student_name = ?
                ORDER BY id DESC
            """, (student_name,))

            records = cursor.fetchall()

        finally:
            connection.close()

        if not records:

            tk.Label(
                file_list_frame,
                text="No files uploaded yet.",
                font=("Arial", 11),
                bg=CARD_COLOR,
                fg=MUTED_COLOR
            ).pack(pady=25)

            return

        for record in records:

            file_id, file_name, file_path, upload_date = record

            file_card = tk.Frame(
                file_list_frame,
                bg="#F8F6FC",
                padx=15,
                pady=12
            )

            file_card.pack(
                fill="x",
                pady=6,
                padx=5
            )

            details = tk.Frame(
                file_card,
                bg="#F8F6FC"
            )

            details.pack(side="left", fill="x", expand=True)

            tk.Label(
                details,
                text=f"📄 {file_name}",
                font=("Arial", 10, "bold"),
                bg="#F8F6FC",
                fg=TEXT_COLOR,
                anchor="w"
            ).pack(anchor="w")

            tk.Label(
                details,
                text=f"Uploaded: {upload_date}",
                font=("Arial", 8),
                bg="#F8F6FC",
                fg=MUTED_COLOR
            ).pack(anchor="w", pady=(4, 0))

            actions = tk.Frame(
                file_card,
                bg="#F8F6FC"
            )

            actions.pack(side="right")

            tk.Button(
                actions,
                text="Open",
                bg=PRIMARY_COLOR,
                fg="white",
                relief="flat",
                padx=12,
                cursor="hand2",
                command=lambda path=file_path: open_file(path)
            ).pack(side="left", padx=4)

            tk.Button(
                actions,
                text="Delete",
                bg="#E85B68",
                fg="white",
                relief="flat",
                padx=12,
                cursor="hand2",
                command=lambda fid=file_id, path=file_path:
                    remove_file(fid, path)
            ).pack(side="left", padx=4)

    # --------------------------------------------------
    # OPEN FILE
    # --------------------------------------------------

    def open_file(file_path):

        if not os.path.exists(file_path):

            messagebox.showerror(
                "File Not Found",
                "The uploaded file could not be found."
            )

            return

        try:
            os.startfile(file_path)

        except Exception as error:

            messagebox.showerror(
                "Error",
                f"Unable to open file:\n{error}"
            )

    # --------------------------------------------------
    # DELETE FILE
    # --------------------------------------------------

    def remove_file(file_id, file_path):

        confirm = messagebox.askyesno(
            "Delete File",
            "Are you sure you want to delete this file?"
        )

        if not confirm:
            return

        connection = connect_db()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                DELETE FROM uploaded_files
                WHERE id = ? AND student_name = ?
            """, (file_id, student_name))

            connection.commit()

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

            return

        finally:
            connection.close()

        if os.path.exists(file_path):

            try:
                os.remove(file_path)

            except OSError as error:

                messagebox.showwarning(
                    "File Warning",
                    f"Database record deleted, but the file could not be removed:\n{error}"
                )

        refresh_files()

        messagebox.showinfo(
            "Success",
            "File deleted successfully."
        )

    # --------------------------------------------------
    # UPLOAD FILE
    # --------------------------------------------------

    def upload_file():

        selected_file = filedialog.askopenfilename(
            title="Select Study Material",
            filetypes=[
                ("PDF Files", "*.pdf")
            ]
        )

        if not selected_file:
            return

        original_name = os.path.basename(selected_file)

        if not original_name.lower().endswith(".pdf"):

            messagebox.showerror(
                "Invalid File",
                "Only PDF files are allowed."
            )

            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

        safe_name = f"{timestamp}_{original_name}"

        destination = os.path.join(
            UPLOAD_DIR,
            safe_name
        )

        try:

            shutil.copy2(
                selected_file,
                destination
            )

            connection = connect_db()

            try:
                cursor = connection.cursor()

                cursor.execute("""
                    INSERT INTO uploaded_files
                    (student_name, file_name, file_path, upload_date)
                    VALUES (?, ?, ?, ?)
                """, (
                    student_name,
                    original_name,
                    destination,
                    datetime.now().strftime("%d-%m-%Y %I:%M %p")
                ))

                connection.commit()

            finally:
                connection.close()

            refresh_files()

            messagebox.showinfo(
                "Upload Successful",
                "Your PDF has been uploaded successfully."
            )

        except Exception as error:

            if os.path.exists(destination):
                os.remove(destination)

            messagebox.showerror(
                "Upload Failed",
                f"Unable to upload file:\n{error}"
            )

    # --------------------------------------------------
    # UPLOAD PAGE UI
    # --------------------------------------------------

    def show_upload_section():

        for widget in page_area.winfo_children():
            widget.destroy()

        # Upload card

        upload_card = tk.Frame(
            page_area,
            bg=CARD_COLOR,
            padx=25,
            pady=25,
            highlightbackground="#E5E0F0",
            highlightthickness=1
        )

        upload_card.pack(fill="x", pady=(0, 20))

        tk.Label(
            upload_card,
            text="Upload Study Materials",
            font=("Arial", 16, "bold"),
            bg=CARD_COLOR,
            fg=TEXT_COLOR
        ).pack(anchor="w")

        tk.Label(
            upload_card,
            text="Upload your chapter notes and study materials in PDF format.",
            font=("Arial", 10),
            bg=CARD_COLOR,
            fg=MUTED_COLOR
        ).pack(anchor="w", pady=(8, 18))

        tk.Button(
            upload_card,
            text="+  Upload PDF",
            font=("Arial", 10, "bold"),
            bg=PRIMARY_COLOR,
            fg="white",
            activebackground="#6240B8",
            activeforeground="white",
            relief="flat",
            padx=22,
            pady=12,
            cursor="hand2",
            command=upload_file
        ).pack(anchor="w")

        # Uploaded files card

        files_card = tk.Frame(
            page_area,
            bg=CARD_COLOR,
            padx=20,
            pady=20,
            highlightbackground="#E5E0F0",
            highlightthickness=1
        )

        files_card.pack(fill="both", expand=True)

        top_row = tk.Frame(files_card, bg=CARD_COLOR)
        top_row.pack(fill="x", pady=(0, 15))

        tk.Label(
            top_row,
            text="My Uploaded Files",
            font=("Arial", 15, "bold"),
            bg=CARD_COLOR,
            fg=TEXT_COLOR
        ).pack(side="left")

        tk.Button(
            top_row,
            text="Refresh",
            bg="#EEE9FA",
            fg=PRIMARY_COLOR,
            relief="flat",
            padx=12,
            cursor="hand2",
            command=refresh_files
        ).pack(side="right")

        # Scrollable file list

        list_container = tk.Frame(
            files_card,
            bg=CARD_COLOR
        )

        list_container.pack(
            fill="both",
            expand=True
        )

        canvas = tk.Canvas(
            list_container,
            bg=CARD_COLOR,
            highlightthickness=0
        )

        scrollbar = tk.Scrollbar(
            list_container,
            orient="vertical",
            command=canvas.yview
        )

        global file_list_frame

        file_list_frame = tk.Frame(
            canvas,
            bg=CARD_COLOR
        )

        file_list_frame.bind(
            "<Configure>",
            lambda event: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas_window = canvas.create_window(
            (0, 0),
            window=file_list_frame,
            anchor="nw"
        )

        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfig(
                canvas_window,
                width=event.width
            )
        )

        canvas.configure(
            yscrollcommand=scrollbar.set
        )

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        refresh_files()

    # --------------------------------------------------
    # PLACEHOLDER PAGES
    # --------------------------------------------------

    def show_placeholder(module_name):

        for widget in page_area.winfo_children():
            widget.destroy()

        card = tk.Frame(
            page_area,
            bg=CARD_COLOR,
            padx=30,
            pady=35
        )

        card.pack(fill="both", expand=True)

        tk.Label(
            card,
            text=module_name,
            font=("Arial", 19, "bold"),
            bg=CARD_COLOR,
            fg=TEXT_COLOR
        ).pack(pady=(40, 10))

        tk.Label(
            card,
            text="This module will be connected next.",
            font=("Arial", 11),
            bg=CARD_COLOR,
            fg=MUTED_COLOR
        ).pack()

    # --------------------------------------------------
    # QUESTION PAPERS NAVIGATION
    # --------------------------------------------------

    def open_question_papers():

        try:

            from modules.question_papers_module import show_question_papers_page

            show_question_papers_page(
                root,
                student_name,
                role="student",
                on_back=lambda: show_upload_page(
                    root,
                    student_name,
                    logout_callback
                )
            )

        except ImportError as error:

            messagebox.showerror(
                "Module Import Error",
                f"Unable to load Question Papers module:\n{error}"
            )

        except Exception as error:

            messagebox.showerror(
                "Error",
                f"Unable to open Question Papers:\n{error}"
            )

    # --------------------------------------------------
    # AI SMART SEARCH NAVIGATION
    # --------------------------------------------------

    def open_smart_search():

        try:
            from modules.search_module import show_smart_search_page

            show_smart_search_page(
                root,
                student_name,
                on_back=lambda: show_upload_page(
                    root,
                    student_name,
                    logout_callback
                )
            )

        except ImportError as error:

            messagebox.showerror(
                "Module Import Error",
                f"Unable to load Smart Search module:\n{error}"
            )

        except Exception as error:

            messagebox.showerror(
                "Smart Search Error",
                f"Unable to open Smart Search:\n{error}"
            )


    # --------------------------------------------------
    # SIDEBAR BUTTONS
    # --------------------------------------------------

    def sidebar_button(text, command):

        button = tk.Button(
            sidebar,
            text=text,
            font=("Arial", 10),
            bg=SIDEBAR_COLOR,
            fg="#E8E1F7",
            activebackground=PRIMARY_COLOR,
            activeforeground="white",
            relief="flat",
            anchor="w",
            padx=25,
            pady=13,
            cursor="hand2",
            command=command
        )

        button.pack(fill="x", padx=8, pady=2)

        return button

    sidebar_button(
        "▣  Dashboard",
        show_upload_section
    )

    sidebar_button(
        "↑  Upload Chapter",
        show_upload_section
    )

    sidebar_button(
        "▤  Question Papers",
        open_question_papers
    )

    sidebar_button(
        "⌕  AI Smart Search",
        open_smart_search
    )

    sidebar_button(
        "✎  AI Answer Assistant",
        lambda: show_placeholder("AI Answer Assistant")
    )

    sidebar_button(
        "↻  Repeated Questions",
        lambda: show_placeholder("Repeated Questions")
    )

    sidebar_button(
        "✓  AI Practice Test",
        lambda: show_placeholder("AI Practice Test")
    )

    sidebar_button(
        "☆  My Bookmarks",
        lambda: show_placeholder("My Bookmarks")
    )

    # --------------------------------------------------
    # LOGOUT
    # --------------------------------------------------

    tk.Frame(
        sidebar,
        bg="#514467",
        height=1
    ).pack(fill="x", padx=15, pady=(25, 15))

    def logout():

        confirm = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        )

        if not confirm:
            return

        if logout_callback:
            logout_callback()
        else:
            messagebox.showinfo(
                "Logout",
                "Please connect the logout callback."
            )

    tk.Button(
        sidebar,
        text="↩  Logout",
        font=("Arial", 10, "bold"),
        bg="#E85B68",
        fg="white",
        activebackground="#C94350",
        activeforeground="white",
        relief="flat",
        padx=20,
        pady=12,
        cursor="hand2",
        command=logout
    ).pack(fill="x", padx=15, pady=10)

    # --------------------------------------------------
    # INITIAL PAGE
    # --------------------------------------------------

    show_upload_section()
