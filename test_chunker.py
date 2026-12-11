
from chunker import chunk_pages

# Simulate one extracted PDF page
pages = [
    {
        "filename": "computer_networks.pdf",
        "page_number": 1,
        "text": "Computer networks allow devices to communicate. " * 60
    }
]

chunks = chunk_pages(pages)

print("Number of chunks:", len(chunks))

for i, chunk in enumerate(chunks, start=1):
    print(f"\nChunk {i}")
    print("Filename:", chunk["filename"])
    print("Page:", chunk["page_number"])
    print("Text length:", len(chunk["text"]))
    print("Text preview:", chunk["text"][:100])
