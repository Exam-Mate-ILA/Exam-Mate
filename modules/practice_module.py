import sqlite3
import random
from datetime import datetime

DB_NAME = "exam_mate.db"


# DATABASE CONNECTION
def connect_db():
    return sqlite3.connect(DB_NAME)


# CREATE TABLES
def create_tables():
    con = connect_db()
    cur = con.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS practice_questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        department TEXT NOT NULL,
        semester INTEGER NOT NULL,
        subject TEXT NOT NULL,
        question TEXT NOT NULL,
        option_a TEXT NOT NULL,
        option_b TEXT NOT NULL,
        option_c TEXT NOT NULL,
        option_d TEXT NOT NULL,
        correct_option TEXT NOT NULL,
        explanation TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS practice_attempts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student TEXT NOT NULL,
        session_id TEXT NOT NULL,
        question_id INTEGER NOT NULL,
        selected_option TEXT NOT NULL,
        is_correct INTEGER NOT NULL,
        attempted_at TEXT NOT NULL,
        FOREIGN KEY(question_id) REFERENCES practice_questions(id)
    )
    """)

    con.commit()
    con.close()


# INSERT SAMPLE QUESTIONS
def insert_sample_questions():
    con = connect_db()
    cur = con.cursor()

    cur.execute("SELECT COUNT(*) FROM practice_questions")

    if cur.fetchone()[0] == 0:
        questions = [
            (
                "CSE", 1, "Python",
                "Which keyword is used to define a function?",
                "function", "def", "define", "fun",
                "B", "The def keyword defines a function."
            ),
            (
                "CSE", 1, "Python",
                "Which data type stores multiple values?",
                "int", "float", "list", "bool",
                "C", "A list stores multiple values."
            ),
            (
                "CSE", 1, "Python",
                "Which symbol is used for comments?",
                "//", "#", "/*", "--",
                "B", "Python uses # for single-line comments."
            ),
            (
                "CSE", 1, "Python",
                "Which function displays output?",
                "input()", "print()", "show()", "display()",
                "B", "print() displays output."
            ),
            (
                "CSE", 1, "Python",
                "Which operator is used for exponentiation?",
                "*", "/", "**", "%",
                "C", "** is the exponentiation operator."
            )
        ]

        cur.executemany("""
        INSERT INTO practice_questions
        (department, semester, subject, question,
         option_a, option_b, option_c, option_d,
         correct_option, explanation)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, questions)

    con.commit()
    con.close()


# DISPLAY SUBJECTS
def show_subjects():
    con = connect_db()
    cur = con.cursor()

    cur.execute("""
    SELECT DISTINCT department, semester, subject
    FROM practice_questions
    ORDER BY department, semester, subject
    """)

    subjects = cur.fetchall()
    con.close()

    if not subjects:
        print("No subjects available.")
        return []

    print("\nAVAILABLE SUBJECTS")

    for i, subject in enumerate(subjects, 1):
        print(
            f"{i}. {subject[0]} | Semester {subject[1]} | {subject[2]}"
        )

    return subjects


# START PRACTICE
def start_practice(student):
    subjects = show_subjects()

    if not subjects:
        return

    try:
        choice = int(input("\nSelect subject number: "))
        if choice < 1 or choice > len(subjects):
            print("Invalid subject selection.")
            return
    except ValueError:
        print("Enter a valid number.")
        return

    department, semester, subject = subjects[choice - 1]

    try:
        count = int(input("Number of questions: "))
        if count <= 0:
            print("Enter a positive number.")
            return
    except ValueError:
        print("Invalid number.")
        return

    con = connect_db()
    cur = con.cursor()

    cur.execute("""
    SELECT id, question, option_a, option_b,
           option_c, option_d, correct_option, explanation
    FROM practice_questions
    WHERE department = ? AND semester = ? AND subject = ?
    """, (department, semester, subject))

    questions = cur.fetchall()
    con.close()

    if not questions:
        print("No questions available.")
        return

    random.shuffle(questions)
    questions = questions[:count]

    score = 0
    session_id = datetime.now().strftime("%Y%m%d%H%M%S%f")

    print("\n================================")
    print("       PRACTICE TEST")
    print("================================")
    print("Subject:", subject)

    for number, q in enumerate(questions, 1):
        qid, question, a, b, c, d, correct, explanation = q

        print(f"\nQuestion {number}: {question}")
        print("A.", a)
        print("B.", b)
        print("C.", c)
        print("D.", d)

        answer = input("\nYour answer (A/B/C/D): ").strip().upper()

        while answer not in ["A", "B", "C", "D"]:
            answer = input("Enter A, B, C or D: ").strip().upper()

        is_correct = int(answer == correct)

        if is_correct:
            score += 1
            print("Correct answer!")
        else:
            print("Incorrect answer.")

        print("Correct option:", correct)

        if explanation:
            print("Explanation:", explanation)

        con = connect_db()
        cur = con.cursor()

        cur.execute("""
        INSERT INTO practice_attempts
        (student, session_id, question_id,
         selected_option, is_correct, attempted_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            student, session_id, qid,
            answer, is_correct, datetime.now().isoformat()
        ))

        con.commit()
        con.close()

    percentage = (score / len(questions)) * 100

    print("\n================================")
    print("         TEST RESULT")
    print("================================")
    print("Student:", student)
    print("Subject:", subject)
    print("Total Questions:", len(questions))
    print("Correct Answers:", score)
    print("Wrong Answers:", len(questions) - score)
    print(f"Percentage: {percentage:.2f}%")
    print("================================")


# PROGRESS TRACKING
def progress_tracking(student):
    con = connect_db()
    cur = con.cursor()

    cur.execute("""
    SELECT COUNT(DISTINCT session_id)
    FROM practice_attempts
    WHERE student = ?
    """, (student,))

    tests = cur.fetchone()[0]

    cur.execute("""
    SELECT COUNT(DISTINCT question_id)
    FROM practice_attempts
    WHERE student = ?
    """, (student,))

    attempted = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM practice_questions")
    total = cur.fetchone()[0]

    progress = (attempted / total * 100) if total else 0

    print("\n========== PROGRESS TRACKING ==========")
    print("Student:", student)
    print("Tests Completed:", tests)
    print("Questions Practiced:", attempted)
    print("Total Available Questions:", total)
    print(f"Progress: {progress:.2f}%")
    print("=======================================")

    con.close()


# SUBJECT-WISE SCORES
def show_scores(student):
    con = connect_db()
    cur = con.cursor()

    cur.execute("""
    SELECT q.subject,
           COUNT(a.id),
           SUM(a.is_correct),
           ROUND(100.0 * SUM(a.is_correct) / COUNT(a.id), 2)
    FROM practice_attempts a
    JOIN practice_questions q ON a.question_id = q.id
    WHERE a.student = ?
    GROUP BY q.subject
    """, (student,))

    results = cur.fetchall()

    print("\n========== SUBJECT SCORES ==========")

    if not results:
        print("No scores available. Start practicing!")
    else:
        for subject, attempted, correct, percentage in results:
            print("\nSubject:", subject)
            print("Questions Attempted:", attempted)
            print("Correct Answers:", correct)
            print("Score:", str(percentage) + "%")

    con.close()


# COMPLETION STATUS
def completion_status(student):
    con = connect_db()
    cur = con.cursor()

    cur.execute("""
    SELECT COUNT(DISTINCT session_id)
    FROM practice_attempts
    WHERE student = ?
    """, (student,))

    completed = cur.fetchone()[0]

    cur.execute("""
    SELECT COUNT(DISTINCT question_id)
    FROM practice_attempts
    WHERE student = ?
    """, (student,))

    attempted = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM practice_questions")
    total = cur.fetchone()[0]

    print("\n========== COMPLETION STATUS ==========")
    print("Completed Practice Tests:", completed)
    print(f"Questions Practiced: {attempted}/{total}")

    if total:
        print(f"Question Completion: {attempted / total * 100:.2f}%")

    print("=======================================")

    con.close()


# ADMIN: ADD QUESTIONS
def add_question():
    print("\n========== ADD PRACTICE QUESTION ==========")

    department = input("Department: ").strip()
    semester = input("Semester: ").strip()
    subject = input("Subject: ").strip()
    question = input("Question: ").strip()

    if not all([department, semester, subject, question]):
        print("All fields are required.")
        return

    try:
        semester = int(semester)
        if semester <= 0:
            raise ValueError
    except ValueError:
        print("Enter a valid semester.")
        return

    a = input("Option A: ").strip()
    b = input("Option B: ").strip()
    c = input("Option C: ").strip()
    d = input("Option D: ").strip()
    correct = input("Correct option (A/B/C/D): ").strip().upper()
    explanation = input("Explanation: ").strip()

    if not all([a, b, c, d]) or correct not in ["A", "B", "C", "D"]:
        print("Invalid options or correct answer.")
        return

    con = connect_db()
    cur = con.cursor()

    cur.execute("""
    INSERT INTO practice_questions
    (department, semester, subject, question,
     option_a, option_b, option_c, option_d,
     correct_option, explanation)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        department, semester, subject, question,
        a, b, c, d, correct, explanation
    ))

    con.commit()
    con.close()

    print("Question added successfully!")


# MAIN MENU
def main():
    create_tables()
    insert_sample_questions()

    print("\n====================================")
    print("       EXAM MATE")
    print("       PRACTICE MODULE")
    print("====================================")

    student = input("Enter student name: ").strip()

    if not student:
        print("Student name is required.")
        return

    while True:
        print("\n========== MAIN MENU ==========")
        print("1. Start Practice")
        print("2. Progress Tracking")
        print("3. View Scores")
        print("4. Completion Status")
        print("5. Add Questions (Admin)")
        print("6. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            start_practice(student)

        elif choice == "2":
            progress_tracking(student)

        elif choice == "3":
            show_scores(student)

        elif choice == "4":
            completion_status(student)

        elif choice == "5":
            add_question()

        elif choice == "6":
            print("Thank you for using Exam Mate!")
            break

        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    main()