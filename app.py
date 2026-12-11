
import streamlit as st

from pdf_reader import extract_text_from_pdf
from chunker import chunk_pages
from search_engine import (
    create_gemini_client,
    embed_chunks,
    search_chunks
)
from answer_generator import (
    generate_answer,
    FALLBACK_MESSAGE
)
from citation_validator import validate_citations


# =====================================
# 1. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="StudyMate AI",
    page_icon="🎓",
    layout="wide"
)


# =====================================
# 2. SESSION STATE
# =====================================

defaults = {
    "pages": [],
    "chunks": [],
    "embedded_chunks": [],
    "document_names": [],
    "chat_history": [],
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =====================================
# 3. CUSTOM CSS
# =====================================

st.markdown("""
<style>
    .main-title {
        font-size: 42px;
        font-weight: 800;
        margin-bottom: 5px;
    }

    .subtitle {
        font-size: 17px;
        color: gray;
        margin-bottom: 25px;
    }

    .stMetric {
        background-color: rgba(128,128,128,0.08);
        padding: 18px;
        border-radius: 12px;
    }

    .welcome-card {
        padding: 25px;
        border-radius: 15px;
        background-color: rgba(128,128,128,0.08);
        margin-top: 20px;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)


# =====================================
# 4. SIDEBAR
# =====================================

with st.sidebar:

    st.title("🎓 StudyMate AI")

    st.caption("Your personal university study assistant")

    st.divider()

    st.subheader("📂 Document Library")

    uploaded_files = st.file_uploader(
        "Upload your course PDFs",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.button(
        "⚡ Process documents",
        use_container_width=True
    ):

        if not uploaded_files:

            st.warning("Please upload at least one PDF.")

        else:

            client = None

            try:

                with st.spinner("Processing your documents..."):

                    all_pages = []

                    for uploaded_file in uploaded_files:

                        pages = extract_text_from_pdf(
                            uploaded_file.getvalue(),
                            uploaded_file.name
                        )

                        all_pages.extend(pages)

                    all_chunks = chunk_pages(all_pages)

                    if not all_chunks:

                        st.error("No extractable text found.")

                    else:

                        client = create_gemini_client()

                        embedded_chunks = embed_chunks(
                            client,
                            all_chunks
                        )

                        st.session_state.pages = all_pages

                        st.session_state.chunks = all_chunks

                        st.session_state.embedded_chunks = embedded_chunks

                        st.session_state.document_names = [
                            file.name for file in uploaded_files
                        ]

                        st.session_state.chat_history = []

                        st.success(
                            "Documents processed successfully!"
                        )

            except Exception as error:

                st.error(f"Processing failed: {error}")

            finally:

                if client is not None:
                    client.close()

    st.divider()

    st.subheader("📚 Your documents")

    if st.session_state.document_names:

        for name in st.session_state.document_names:
            st.write(f"📄 {name}")

        selected_document = st.selectbox(
            "Select a document",
            st.session_state.document_names
        )

        if st.button(
            "🗑️ Delete selected document",
            use_container_width=True
        ):

            st.session_state.pages = [
                page for page in st.session_state.pages
                if page["filename"] != selected_document
            ]

            st.session_state.chunks = [
                chunk for chunk in st.session_state.chunks
                if chunk["filename"] != selected_document
            ]

            st.session_state.embedded_chunks = [
                chunk for chunk in st.session_state.embedded_chunks
                if chunk["filename"] != selected_document
            ]

            st.session_state.document_names = [
                name for name in st.session_state.document_names
                if name != selected_document
            ]

            st.session_state.chat_history = []

            st.rerun()

    else:

        st.info("No documents uploaded yet.")

    st.divider()

    if st.button(
        "🧹 Clear all documents",
        use_container_width=True
    ):

        st.session_state.pages = []
        st.session_state.chunks = []
        st.session_state.embedded_chunks = []
        st.session_state.document_names = []
        st.session_state.chat_history = []

        st.rerun()

    if st.button(
        "💬 Clear conversation",
        use_container_width=True
    ):

        st.session_state.chat_history = []

        st.rerun()

    st.divider()

    st.caption("Powered by Google Gemini")


# =====================================
# 5. MAIN HEADER
# =====================================

st.markdown(
    '<div class="main-title">Welcome to StudyMate AI 👋</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Study smarter. Search your university documents '
    'and get answers supported by page-level citations.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# =====================================
# 6. DASHBOARD STATISTICS
# =====================================

total_documents = len(st.session_state.document_names)

total_pages = len(st.session_state.pages)

total_chunks = len(st.session_state.embedded_chunks)

total_questions = len(st.session_state.chat_history)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "📚 Documents",
    total_documents
)

col2.metric(
    "📄 Pages",
    total_pages
)

col3.metric(
    "🔍 Indexed chunks",
    total_chunks
)

col4.metric(
    "💬 Questions",
    total_questions
)

st.divider()


# =====================================
# 7. CHAT SECTION
# =====================================

st.header("💬 Ask your course assistant")

st.caption(
    "Ask questions about your uploaded university materials."
)

if not st.session_state.embedded_chunks:

    st.markdown("""
    <div class="welcome-card">
        <h3>👋 Welcome to your study space!</h3>
        <p>
            Upload your course PDFs using the sidebar,
            process them, and start asking questions.
        </p>
        <p>
            Your answers will include references to
            the original documents and page numbers.
        </p>
    </div>
    """, unsafe_allow_html=True)

else:

    # Display conversation history

    for conversation in st.session_state.chat_history:

        with st.chat_message("user"):

            st.write(conversation["question"])

        with st.chat_message("assistant"):

            st.write(conversation["answer"])

            if conversation["answer"] != FALLBACK_MESSAGE:

                if conversation["citations_valid"]:

                    st.caption(
                        "✓ Citations match retrieved sources."
                    )

                else:

                    st.warning(
                        "Some citations could not be verified."
                    )

            if conversation["sources"]:

                with st.expander("📖 View source passages"):

                    for index, chunk in enumerate(
                        conversation["sources"],
                        start=1
                    ):

                        st.markdown(
                            f"**Source {index}: "
                            f"{chunk['filename']} "
                            f"(Page {chunk['page_number']})**"
                        )

                        st.write(chunk["text"])

    # User question input

    question = st.chat_input(
        "Ask a question about your uploaded documents..."
    )

    if question:

        client = None

        try:

            with st.spinner("Searching your documents..."):

                client = create_gemini_client()

                retrieved_chunks = search_chunks(
                    client,
                    st.session_state.embedded_chunks,
                    question,
                    top_k=3
                )

                answer = generate_answer(
                    client,
                    question,
                    retrieved_chunks
                )

                citations_valid = (
                    answer == FALLBACK_MESSAGE
                    or (
                        bool(retrieved_chunks)
                        and validate_citations(
                            answer,
                            retrieved_chunks
                        )
                    )
                )

                st.session_state.chat_history.append({
                    "question": question,
                    "answer": answer,
                    "sources": retrieved_chunks,
                    "citations_valid": citations_valid
                })

            st.rerun()

        except Exception as error:

            st.error(f"An error occurred: {error}")

        finally:

            if client is not None:
                client.close()


# =====================================
# 8. FOOTER
# =====================================

st.divider()

st.caption(
    "🎓 StudyMate AI | Python • Streamlit • Google Gemini"
)
