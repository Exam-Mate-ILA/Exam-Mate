import tkinter as tk
from modules.upload_module import show_upload_page
from database import create_table

def main():
    create_table()
    print("Exam-Mate application started!")

    root = tk.Tk()
    root.title("Exam-Mate")
    root.geometry("1030x600")

    show_upload_page(root, "Student")

    root.mainloop()

if __name__ == "__main__":
    main()