from fpdf import FPDF

pdf = FPDF()
pdf.add_page()
pdf.set_font("Arial", size=12)

commands = [
    ("cd ...", "Navigate to your project folder"),
    ("venv\\Scripts\\activate", "Activate virtual environment"),
    ("pip install ...", "Install all required packages"),
    ("set FLASK_APP=app.py", "Set Flask app (CMD)"),
    ("python -m flask --version", "Verify Flask CLI works"),
    ("python -m flask db init", "Initialize migrations folder"),
    ("python -m flask db migrate -m 'Add is_verified column'", "Generate migration"),
    ("python -m flask db upgrade", "Apply migration to DB"),
    ("python -m flask shell", "Test DB in shell"),
]

for cmd, purpose in commands:
    pdf.multi_cell(0, 8, f"{cmd}  -->  {purpose}")

pdf.output("Flask_Migration_Commands.pdf")
