
import fitz
from pdf_reader import extract_text_from_pdf

# Create a small sample PDF for testing
pdf = fitz.open()
page = pdf.new_page()
page.insert_text(
    (72, 72),
    "StudyMate AI PDF extraction test."
)

pdf_bytes = pdf.tobytes()
pdf.close()

# Extract the text
results = extract_text_from_pdf(
    pdf_bytes,
    "sample.pdf"
)

for result in results:
    print("Filename:", result["filename"])
    print("Page:", result["page_number"])
    print("Text:", result["text"])
