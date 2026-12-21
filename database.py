import sqlite3

DB_NAME = "exam_mate.db"

def connect_db():
    connection = sqlite3.connect(DB_NAME)
    return connection


def create_table():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subjects (
            subject_id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_name TEXT NOT NULL,
            semester INTEGER NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS answers (
            answer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_id INTEGER,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            marks INTEGER,
            FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS paper_files (
            paper_id INTEGER PRIMARY KEY AUTOINCREMENT,
            department TEXT NOT NULL,
            semester INTEGER NOT NULL,
            subject TEXT NOT NULL,
            exam_name TEXT,
            exam_year INTEGER,
            question_file TEXT NOT NULL,
            answer_file TEXT NOT NULL
        )
    """)

    
    connection.commit()
    connection.close()

    print("Subjects table created successfully!")


if __name__ == "__main__":
    create_table()


