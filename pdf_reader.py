
import fitz


def extract_text_from_pdf(pdf_bytes, filename):
    """
    Extract text from every page of a PDF.
    Preserve the original filename and page number.
    """

    try:
        document = fitz.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        pages = []

        for page_number, page in enumerate(document, start=1):
            text = page.get_text("text").strip()

            pages.append({
                "filename": filename,
                "page_number": page_number,
                "text": text
            })

        document.close()

        if not pages:
            raise ValueError("The PDF contains no pages.")

        if not any(page["text"] for page in pages):
            raise ValueError(
                "No extractable text found. "
                "This PDF may be scanned or image-based."
            )

        return pages

    except Exception as error:
        raise ValueError(
            f"Could not process '{filename}': {error}"
        ) from error
