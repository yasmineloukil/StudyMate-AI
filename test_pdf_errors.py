
from pdf_reader import extract_text_from_pdf

# Test 1: Empty PDF
print("\nTEST 1: Empty PDF")

try:
    extract_text_from_pdf(b"", "empty.pdf")
except ValueError as error:
    print("Successfully detected:", error)


# Test 2: Corrupted PDF
print("\nTEST 2: Corrupted PDF")

try:
    extract_text_from_pdf(
        b"This is not a valid PDF",
        "corrupted.pdf"
    )
except ValueError as error:
    print("Successfully detected:", error)
