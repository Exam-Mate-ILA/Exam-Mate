import sqlite3
from tkinter import *
from tkinter import messagebox


# Get answer from SQLite database
def get_answer(question):

    connection = sqlite3.connect("exam_mate.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT question, answer
        FROM answers
        WHERE question LIKE ?
    """, ('%' + question + '%',))

    result = cursor.fetchone()

    connection.close()

    if result:
        return result[1]
    else:
        return "Sorry! No answer found for this question."


# Display answer
def show_answer():

    question = question_entry.get()

    if not question.strip():
        messagebox.showwarning(
            "Warning",
            "Please enter a question!"
        )
        return

    answer = get_answer(question)

    answer_box.delete("1.0", END)
    answer_box.insert(END, answer)


# Main window
root = Tk()
root.title("Exam Mate - Answer Assistant")
root.geometry("600x500")


# Heading
Label(
    root,
    text="Exam Mate - AI Learning Assistant",
    font=("Arial", 18, "bold")
).pack(pady=20)


# Question input
Label(
    root,
    text="Enter Your Question:",
    font=("Arial", 12)
).pack()

question_entry = Entry(root, width=60)
question_entry.pack(pady=10)


# Get Answer button
Button(
    root,
    text="Get Answer",
    command=show_answer
).pack(pady=10)


# Answer display
answer_box = Text(root, height=12, width=65)
answer_box.pack(pady=15)


# Run application
root.mainloop()