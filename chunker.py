
def chunk_pages(pages, chunk_size=1000, overlap=200):
    """
    Split extracted PDF pages into smaller text chunks.
    Preserve the original filename and page number.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be non-negative and smaller than chunk size.")

    chunks = []

    for page in pages:
        text = page["text"].strip()

        if not text:
            continue

        start = 0

        while start < len(text):
            end = min(start + chunk_size, len(text))

            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "filename": page["filename"],
                    "page_number": page["page_number"],
                    "text": chunk_text
                })

            if end == len(text):
                break

            start = end - overlap

    return chunks
