
from search_engine import (
    create_gemini_client,
    embed_chunks,
    search_chunks
)

# Sample document passages
chunks = [
    {
        "filename": "computer_networks.pdf",
        "page_number": 1,
        "text": (
            "A computer network connects multiple devices "
            "to exchange information and resources."
        )
    },
    {
        "filename": "computer_networks.pdf",
        "page_number": 2,
        "text": (
            "TCP is a transport protocol that provides "
            "reliable and ordered delivery of data."
        )
    },
    {
        "filename": "computer_networks.pdf",
        "page_number": 3,
        "text": (
            "An IP address identifies a device on a network "
            "and helps route data between devices."
        )
    }
]

try:
    client = create_gemini_client()

    print("Generating document embeddings...")

    embedded_chunks = embed_chunks(client, chunks)

    print("Searching for relevant passages...")

    question = "How does TCP ensure reliable communication?"

    results = search_chunks(
        client,
        embedded_chunks,
        question,
        top_k=2
    )

    print("\nQuestion:", question)
    print("\nSearch results:")

    for result in results:
        print("\nFilename:", result["filename"])
        print("Page:", result["page_number"])
        print("Similarity:", round(result["score"], 4))
        print("Passage:", result["text"])

    client.close()

except Exception as e:
    print("Error:", e)
