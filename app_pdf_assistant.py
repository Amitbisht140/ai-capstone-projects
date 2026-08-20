import os
import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader
from google import genai

# 1. Page Setup
st.set_page_config(page_title="AI Document Assistant", page_icon="📄", layout="wide")
st.title("📄 AI Document & PDF Assistant")
st.write("Upload any PDF document to ask questions, generate summaries, or create practice quizzes!")

# 2. Load API Key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# Sidebar Configuration
with st.sidebar:
    st.header("Settings")
    if not api_key:
        api_key = st.text_input("Enter Gemini API Key:", type="password")
    
    st.markdown("---")
    st.markdown("### 📌 Instructions")
    st.markdown("""
    1. Upload a PDF file in the main panel.
    2. Use **Chat** to ask questions about the document.
    3. Use **Summary** for key takeaways.
    4. Use **Quiz** for practice questions.
    """)

if not api_key:
    st.warning("Please provide a Gemini API Key in the `.env` file or sidebar to proceed.")
    st.stop()

# Initialize Gemini Client
client = genai.Client(api_key=api_key)

# Function to extract text from uploaded PDF
def extract_text_from_pdf(pdf_file):
    pdf_reader = PdfReader(pdf_file)
    text = ""
    for page in pdf_reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted + "\n"
    return text

# 3. File Upload Interface
uploaded_file = st.file_uploader("Upload your PDF document", type=["pdf"])

if uploaded_file is not None:
    # Process PDF Text
    with st.spinner("Extracting content from PDF..."):
        document_text = extract_text_from_pdf(uploaded_file)
    
    st.success(f"Successfully processed **{uploaded_file.name}** ({len(document_text)} characters extracted)!")

    # Layout Tabs for Features
    tab1, tab2, tab3 = st.tabs(["💬 Document Q&A", "📝 Auto-Summary", "🧩 Quiz Generator"])

    # TAB 1: Document Q&A
    with tab1:
        st.subheader("Ask Questions About Your Document")
        
        if "pdf_messages" not in st.session_state:
            st.session_state.pdf_messages = []

        # Render chat history
        for msg in st.session_state.pdf_messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        # Chat Input
        if question := st.chat_input("Type your question about the document..."):
            st.chat_message("user").markdown(question)
            st.session_state.pdf_messages.append({"role": "user", "content": question})

            prompt = f"""You are an intelligent document research assistant.
Answer the user's question accurately using ONLY the provided document content below.

DOCUMENT CONTENT:
{document_text[:15000]}

USER QUESTION:
{question}
"""

            try:
                with st.spinner("Analyzing document content..."):
                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt,
                    )
                
                answer = response.text
                with st.chat_message("assistant"):
                    st.markdown(answer)
                
                st.session_state.pdf_messages.append({"role": "assistant", "content": answer})
            except Exception as e:
                st.error(f"An error occurred: {e}")

    # TAB 2: Summary
    with tab2:
        st.subheader("Generate Executive Summary")
        st.write("Click the button below to get an instant breakdown of the key points.")
        
        if st.button("Generate Summary", type="primary"):
            prompt = f"""Provide a comprehensive, structured summary of the following document.
Include an Executive Summary, Key Highlights in bullet points, and Main Conclusions.

DOCUMENT CONTENT:
{document_text[:15000]}
"""
            try:
                with st.spinner("Generating summary..."):
                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt,
                    )
                st.markdown("### Document Summary")
                st.markdown(response.text)
            except Exception as e:
                st.error(f"An error occurred: {e}")

    # TAB 3: Quiz Generator
    with tab3:
        st.subheader("Generate Practice Quiz")
        st.write("Create a multiple-choice quiz based on the uploaded document for testing knowledge.")
        
        if st.button("Create 5-Question Quiz", type="primary"):
            prompt = f"""Based on the document below, create a 5-question multiple-choice quiz (MCQ).
Format each question with options A, B, C, D. Include an Answer Key with short explanations at the end.

DOCUMENT CONTENT:
{document_text[:15000]}
"""
            try:
                with st.spinner("Creating practice quiz..."):
                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt,
                    )
                st.markdown("### Practice Test")
                st.markdown(response.text)
            except Exception as e:
                st.error(f"An error occurred: {e}")

else:
    st.info("👆 Please upload a PDF file above to unlock Q&A, Summarization, and Quiz generation features.")