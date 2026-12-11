
import os
import numpy as np
from google import genai
from google.genai import types


MODEL_NAME = "gemini-embedding-001"


def create_gemini_client():
    api_key = os.getenv("YESMIN")

    if not api_key:
        raise ValueError("Gemini API key not found!")

    return genai.Client(api_key=api_key)


def generate_embedding(client, text, task_type):
    if not text or not text.strip():
        raise ValueError("Cannot generate an embedding for empty text.")

    response = client.models.embed_content(
        model=MODEL_NAME,
        contents=text,
        config=types.EmbedContentConfig(
            task_type=task_type
        )
    )

    if not response.embeddings:
        raise ValueError("Gemini returned no embedding.")

    return response.embeddings[0].values


def cosine_similarity(vector_a, vector_b):
    vector_a = np.array(vector_a, dtype=float)
    vector_b = np.array(vector_b, dtype=float)

    norm_a = np.linalg.norm(vector_a)
    norm_b = np.linalg.norm(vector_b)

    if norm_a == 0 or norm_b == 0:
        return 0.0

    if vector_a.shape != vector_b.shape:
        return 0.0

    return float(
        np.dot(vector_a, vector_b) / (norm_a * norm_b)
    )


def embed_chunks(client, chunks):
    embedded_chunks = []

    for chunk in chunks:
        embedding = generate_embedding(
            client,
            chunk["text"],
            "RETRIEVAL_DOCUMENT"
        )

        new_chunk = chunk.copy()
        new_chunk["embedding"] = embedding

        embedded_chunks.append(new_chunk)

    return embedded_chunks


def search_chunks(
    client,
    chunks,
    question,
    top_k=3,
    min_similarity=0.45
):
    if not chunks:
        return []

    if not question or not question.strip():
        return []

    question_embedding = generate_embedding(
        client,
        question,
        "QUESTION_ANSWERING"
    )

    scored_chunks = []

    for chunk in chunks:

        embedding = chunk.get("embedding")

        if not embedding:
            continue

        similarity = cosine_similarity(
            question_embedding,
            embedding
        )

        if similarity >= min_similarity:

            scored_chunks.append({
                "filename": chunk["filename"],
                "page_number": chunk["page_number"],
                "text": chunk["text"],
                "score": similarity
            })

    scored_chunks.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return scored_chunks[:top_k]
