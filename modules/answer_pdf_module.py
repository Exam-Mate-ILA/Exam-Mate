import os
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


BASE_DIR = Path(__file__).resolve().parent.parent
PDF_FOLDER = BASE_DIR / "answer_pdfs"


def generate_answer_pdf(question, answer):

    PDF_FOLDER.mkdir(exist_ok=True)

    pdf_path = PDF_FOLDER / "answer_sheet.pdf"

    pdf = canvas.Canvas(str(pdf_path), pagesize=A4)

    width, height = A4

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, height - 50, "EXAM MATE - ANSWER SHEET")

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, height - 100, "Question:")

    pdf.setFont("Helvetica", 11)
    y = height - 125

    for line in question.splitlines():
        pdf.drawString(50, y, line[:90])
        y -= 18

    y -= 20

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Answer:")

    pdf.setFont("Helvetica", 11)
    y -= 25

    for line in answer.splitlines():
        if y < 50:
            pdf.showPage()
            pdf.setFont("Helvetica", 11)
            y = height - 50

        pdf.drawString(50, y, line[:90])
        y -= 18

    pdf.save()

    return str(pdf_path)