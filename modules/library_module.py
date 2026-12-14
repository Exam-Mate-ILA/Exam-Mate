from database import connect_db


def create_library_table():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS question_papers (
            paper_id INTEGER PRIMARY KEY AUTOINCREMENT,
            paper_title TEXT NOT NULL,
            subject_name TEXT NOT NULL,
            semester INTEGER NOT NULL,
            exam_year INTEGER NOT NULL,
            file_path TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()

    print("Question paper library table created successfully!")


def add_question_paper(paper_title, subject_name, semester, exam_year, file_path):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO question_papers
        (paper_title, subject_name, semester, exam_year, file_path)
        VALUES (?, ?, ?, ?, ?)
    """, (paper_title, subject_name, semester, exam_year, file_path))

    connection.commit()
    connection.close()

    print("Question paper added successfully!")


def view_question_papers():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM question_papers")
    papers = cursor.fetchall()

    connection.close()

    if not papers:
        print("No question papers available.")
        return

    print("\n----- QUESTION PAPER LIBRARY -----")

    for paper in papers:
        print(f"""
Paper ID: {paper[0]}
Title: {paper[1]}
Subject: {paper[2]}
Semester: {paper[3]}
Year: {paper[4]}
File Path: {paper[5]}
-----------------------------------
""")


def search_question_papers(subject_name):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM question_papers
        WHERE subject_name LIKE ?
    """, ('%' + subject_name + '%',))

    papers = cursor.fetchall()
    connection.close()

    if not papers:
        print("No matching question papers found.")
        return

    print("\n----- SEARCH RESULTS -----")

    for paper in papers:
        print(f"""
Paper ID: {paper[0]}
Title: {paper[1]}
Subject: {paper[2]}
Semester: {paper[3]}
Year: {paper[4]}
File Path: {paper[5]}
-----------------------------------
""")