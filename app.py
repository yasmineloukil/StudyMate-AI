
import streamlit as st

st.set_page_config(
    page_title="StudyMate AI",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 StudyMate AI")
st.write("Your AI-powered university study assistant.")

st.header("Upload your course materials")

uploaded_files = st.file_uploader(
    "Choose your PDF documents",
    type=["pdf"],
    accept_multiple_files=True
)

if uploaded_files:
    st.success("Documents uploaded successfully!")
    for file in uploaded_files:
        st.write(f"📄 {file.name}")

st.header("Ask your course assistant")

question = st.text_input("Enter your question:")

if st.button("Submit question"):
    if question:
        st.info("Your question will be processed here.")
    else:
        st.warning("Please enter a question.")
