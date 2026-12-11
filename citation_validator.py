
import re


def validate_citations(answer, retrieved_chunks):
    """
    Check whether every citation refers to a retrieved
    PDF filename and page number.
    """

    if not answer or not retrieved_chunks:
        return False

    valid_sources = {
        (chunk["filename"], chunk["page_number"])
        for chunk in retrieved_chunks
    }

    citations = re.findall(
        r"\[([^,\]]+),\s*Page\s+(\d+)\]",
        answer
    )

    if not citations:
        return False

    for filename, page in citations:
        citation = (filename.strip(), int(page))

        if citation not in valid_sources:
            return False

    return True
