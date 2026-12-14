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

    connection.commit()
    connection.close()

    print("Subjects table created successfully!")