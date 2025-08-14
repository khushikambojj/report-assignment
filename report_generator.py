from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

def generate_pdf(content, filename="sample_outputs/test.pdf"):
    os.makedirs(os.path.dirname(filename), exist_ok=True)

    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter

    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, height - 50, "AI Research Report (Dummy Test)")

    c.setFont("Helvetica", 12)
    y = height - 100
    for line in content.split("\n"):
        c.drawString(100, y, line)
        y -= 15

    c.save()
    print(f"PDF generated: {filename}")
# src/agents/report_generator.py
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os
from datetime import date
import textwrap

def generate_pdf(content, filename="sample_outputs/report.pdf", title="AI Research Report"):
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter

    # Title
    c.setFont("Helvetica-Bold", 18)
    c.drawString(80, height - 60, title)
    c.setFont("Helvetica", 10)
    c.drawString(80, height - 80, f"Date: {date.today()}")

    # Body text with wrapping
    y = height - 110
    wrapper = textwrap.TextWrapper(width=90)
    for paragraph in content.split("\n\n"):
        lines = wrapper.wrap(paragraph)
        for line in lines:
            c.drawString(80, y, line)
            y -= 14
            if y < 60:
                c.showPage()
                y = height - 60
        y -= 8  # paragraph gap

    c.save()
    print(f"[report] PDF generated: {filename}")
