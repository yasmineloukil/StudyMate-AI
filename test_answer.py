
from search_engine import create_gemini_client
from answer_generator import generate_answer


client = create_gemini_client()

try:

    retrieved_chunks = [
        {
            "filename": "computer_networks.pdf",
            "page_number": 2,
            "text": (
                "TCP is a transport protocol that provides "
                "reliable and ordered delivery of data."
            )
        }
    ]

    # Test 1: Supported question
    question1 = "What is TCP?"

    print("\nTEST 1: Supported question")

    answer1 = generate_answer(
        client,
        question1,
        retrieved_chunks
    )

    print(answer1)

    # Test 2: No retrieved passages
    question2 = "What is quantum mechanics?"

    print("\nTEST 2: Unsupported question")

    answer2 = generate_answer(
        client,
        question2,
        []
    )

    print(answer2)

finally:
    client.close()
