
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


# ==========================================
# 1. CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="StudyMate AI | Smart Learning",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 2. SESSION STATE
# ==========================================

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


# ==========================================
# 3. PREMIUM DESIGN SYSTEM
# ==========================================

st.markdown("""
<style>

/* Main application */

.stApp {
    background: #f6f8fc;
    color: #172033;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Typography */

html, body, [class*="css"] {
    font-family: Inter, -apple-system, BlinkMacSystemFont,
                 "Segoe UI", sans-serif;
}

h1, h2, h3 {
    color: #172033;
    letter-spacing: -0.6px;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background: #101a30;
}

[data-testid="stSidebar"] * {
    color: #edf2ff;
}

[data-testid="stSidebar"] .stCaption {
    color: #a8b4ca;
}

[data-testid="stSidebar"] [data-testid="stFileUploader"] {
    background: #1a2944;
    border: 1px dashed #53688f;
    border-radius: 12px;
    padding: 12px;
}

[data-testid="stSidebar"] [data-testid="stFileUploader"] * {
    color: #edf2ff;
}

/* Sidebar buttons */

[data-testid="stSidebar"] .stButton > button {
    background: #263a5d;
    color: white;
    border: 1px solid #3b5076;
    border-radius: 10px;
    min-height: 42px;
    transition: all 0.2s ease;
}

[data-testid="stSidebar"] .stButton > button:hover {
    background: #385783;
    border-color: #7899d2;
}

/* Main buttons */

.stButton > button {
    border-radius: 10px;
    min-height: 42px;
    font-weight: 600;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    transform: translateY(-1px);
}

/* Hero section */

.hero {
    background: linear-gradient(
        120deg,
        #142442 0%,
        #233d68 58%,
        #514b91 100%
    );
    border-radius: 20px;
    padding: 36px;
    color: white;
    margin-bottom: 25px;
    box-shadow: 0 12px 35px rgba(26, 43, 77, 0.13);
}

.hero h1 {
    color: white !important;
    font-size: 36px;
    font-weight: 800;
    margin: 8px 0;
}

.hero p {
    color: #d8e2f7;
    font-size: 15px;
    margin-bottom: 0;
}

.hero-tag {
    display: inline-block;
    color: #dce8ff;
    background: rgba(255,255,255,0.12);
    padding: 6px 12px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
}

/* Metric cards */

.metric-card {
    background: white;
    border: 1px solid #e6eaf2;
    border-radius: 15px;
    padding: 20px;
    box-shadow: 0 4px 15px rgba(30, 45, 75, 0.035);
    min-height: 120px;
}

.metric-label {
    color: #748198;
    font-size: 13px;
    font-weight: 600;
}

.metric-value {
    color: #18243a;
    font-size: 29px;
    font-weight: 800;
    margin-top: 9px;
}

.metric-icon {
    font-size: 20px;
}

/* Section headings */

.section-heading {
    font-size: 21px;
    font-weight: 750;
    color: #18243a;
    margin-top: 24px;
    margin-bottom: 5px;
}

.section-description {
    font-size: 13px;
    color: #8490a4;
    margin-bottom: 18px;
}

/* Information cards */

.info-card {
    background: white;
    border: 1px solid #e6eaf2;
    border-radius: 15px;
    padding: 23px;
    margin-bottom: 16px;
}

.empty-state {
    background: white;
    border: 1px dashed #cbd5e5;
    border-radius: 16px;
    padding: 35px 20px;
    text-align: center;
}

.empty-state h3 {
    font-size: 19px;
    margin-bottom: 8px;
}

.empty-state p {
    color: #7c879a;
    font-size: 14px;
}

/* Chat */

[data-testid="stChatMessage"] {
    background: white;
    border: 1px solid #e8edf5;
    border-radius: 14px;
    padding: 13px;
    margin-bottom: 12px;
}

/* Chat input */

[data-testid="stChatInput"] {
    border-radius: 14px;
}

/* Expanders */

[data-testid="stExpander"] {
    background: white;
    border: 1px solid #e6eaf2;
    border-radius: 12px;
}

/* Select boxes */

[data-baseweb="select"] > div {
    border-radius: 9px;
}

/* Dividers */

hr {
    border-color: #e6eaf2;
}

/* Footer */

.footer {
    text-align: center;
    color: #8b96a9;
    font-size: 12px;
    padding: 20px 0 5px 0;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 4. REUSABLE UI COMPONENTS
# ==========================================

def metric_card(icon, label, value):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">{icon}</div>
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


def section_title(title, description):
    st.markdown(
        f'<div class="section-heading">{title}</div>'
        f'<div class="section-description">{description}</div>',
        unsafe_allow_html=True
    )


# ==========================================
# 5. SIDEBAR DOCUMENT MANAGEMENT
# ==========================================

with st.sidebar:

    st.markdown(
        "<h2 style='color:white;margin-bottom:0;'>🎓 StudyMate AI</h2>",
        unsafe_allow_html=True
    )

    st.caption("YOUR PERSONAL LEARNING SPACE")

    st.divider()

    st.markdown("### 📚 Document library")

    uploaded_files = st.file_uploader(
        "Import your course materials",
        type=["pdf"],
        accept_multiple_files=True,
        help="Upload one or more PDF course documents."
    )

    if st.button(
        "⚡  Process documents",
        use_container_width=True,
        type="primary"
    ):

        if not uploaded_files:
            st.warning("Please select at least one PDF.")

        else:

            client = None

            try:

                with st.spinner("Extracting and indexing documents..."):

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

                        st.success("Your documents are ready!")

            except Exception as error:
                st.error(f"Processing failed: {error}")

            finally:
                if client is not None:
                    client.close()

    st.divider()

    st.markdown("### 📁 Your files")

    if st.session_state.document_names:

        st.caption(
            f"{len(st.session_state.document_names)} document(s) indexed"
        )

        for name in st.session_state.document_names:
            st.markdown(f"📄 {name}")

        selected_document = st.selectbox(
            "Choose a document to remove",
            st.session_state.document_names
        )

        if st.button("🗑️  Remove document", use_container_width=True):

            st.session_state.pages = [
                p for p in st.session_state.pages
                if p["filename"] != selected_document
            ]

            st.session_state.chunks = [
                c for c in st.session_state.chunks
                if c["filename"] != selected_document
            ]

            st.session_state.embedded_chunks = [
                c for c in st.session_state.embedded_chunks
                if c["filename"] != selected_document
            ]

            st.session_state.document_names = [
                n for n in st.session_state.document_names
                if n != selected_document
            ]

            st.session_state.chat_history = []

            st.rerun()

    else:

        st.caption("Your library is currently empty.")

    st.divider()

    if st.button("🧹  Clear all documents", use_container_width=True):

        st.session_state.pages = []
        st.session_state.chunks = []
        st.session_state.embedded_chunks = []
        st.session_state.document_names = []
        st.session_state.chat_history = []

        st.rerun()

    if st.button("💬  Clear conversation", use_container_width=True):

        st.session_state.chat_history = []

        st.rerun()

    st.divider()

    st.markdown(
        "<p style='color:#8fa1bf;font-size:12px;'>"
        "POWERED BY GOOGLE GEMINI<br>"
        "Built for smarter learning."
        "</p>",
        unsafe_allow_html=True
    )


# ==========================================
# 6. HERO
# ==========================================

st.markdown("""
<div class="hero">
    <span class="hero-tag">✦ YOUR AI STUDY COMPANION</span>
    <h1>Study smarter. Learn deeper.</h1>
    <p>
        Your university materials, transformed into an intelligent
        learning experience. Ask questions and explore your courses
        with document-grounded AI.
    </p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# 7. DASHBOARD METRICS
# ==========================================

total_documents = len(st.session_state.document_names)
total_pages = len(st.session_state.pages)
total_chunks = len(st.session_state.embedded_chunks)
total_questions = len(st.session_state.chat_history)

c1, c2, c3, c4 = st.columns(4)

with c1:
    metric_card("📚", "Documents", total_documents)

with c2:
    metric_card("📄", "Total pages", total_pages)

with c3:
    metric_card("🔍", "Indexed chunks", total_chunks)

with c4:
    metric_card("💬", "Questions asked", total_questions)


# ==========================================
# 8. CHAT WORKSPACE
# ==========================================

section_title(
    "Your study workspace",
    "Ask questions and discover insights from your course documents."
)

if not st.session_state.embedded_chunks:

    st.markdown("""
    <div class="empty-state">
        <h3>✨ Your learning space is ready</h3>
        <p>
            Start by importing your university PDFs from the sidebar.
            Once indexed, you can ask questions and receive
            answers supported by page-level citations.
        </p>
    </div>
    """, unsafe_allow_html=True)

else:

    # Previous conversation

    for conversation in st.session_state.chat_history:

        with st.chat_message("user"):
            st.write(conversation["question"])

        with st.chat_message("assistant"):

            st.write(conversation["answer"])

            if conversation["answer"] != FALLBACK_MESSAGE:

                if conversation["citations_valid"]:
                    st.caption("✓ Citation references verified.")
                else:
                    st.warning(
                        "Some citation references could not be verified."
                    )

            if conversation["sources"]:

                with st.expander("📖 Explore supporting passages"):

                    for index, chunk in enumerate(
                        conversation["sources"],
                        start=1
                    ):

                        st.markdown(
                            f"**Source {index} — "
                            f"{chunk['filename']} | "
                            f"Page {chunk['page_number']}**"
                        )

                        st.write(chunk["text"])

                        if index < len(conversation["sources"]):
                            st.divider()

    # New question

    question = st.chat_input(
        "Ask anything about your uploaded course materials..."
    )

    if question:

        client = None

        try:

            with st.spinner("Analyzing your course materials..."):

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

            st.error(f"Something went wrong: {error}")

        finally:

            if client is not None:
                client.close()


# ==========================================
# 9. FOOTER
# ==========================================

st.divider()

st.markdown("""
<div class="footer">
    <strong>StudyMate AI</strong> · Intelligent learning,
    powered by Python, Streamlit and Google Gemini.
</div>
""", unsafe_allow_html=True)
