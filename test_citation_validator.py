
from citation_validator import validate_citations

retrieved_chunks = [
    {
        "filename": "computer_networks.pdf",
        "page_number": 2,
        "text": "TCP provides reliable and ordered delivery."
    }
]

# Test 1: Correct citation
answer1 = (
    "TCP provides reliable delivery "
    "[computer_networks.pdf, Page 2]."
)

# Test 2: Incorrect page
answer2 = (
    "TCP provides reliable delivery "
    "[computer_networks.pdf, Page 9]."
)

# Test 3: Incorrect filename
answer3 = (
    "TCP provides reliable delivery "
    "[other_document.pdf, Page 2]."
)

print("TEST 1:", validate_citations(answer1, retrieved_chunks))
print("TEST 2:", validate_citations(answer2, retrieved_chunks))
print("TEST 3:", validate_citations(answer3, retrieved_chunks))
