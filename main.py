from modules.upload_module import show_upload_page
from database import create_table

def main():
    create_table()
    print("Exam-Mate application started!")
    show_upload_page()

if __name__ == "__main__":
    main()