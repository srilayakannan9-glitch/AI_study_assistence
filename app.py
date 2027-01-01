import streamlit as st
from pypdf import PdfReader

# Import Flashcard functions
from FlashCards import (
    generate_flashcards,
    save_flashcards,
    display_flashcards
)

# Import Summarizer functions
from Summarizer import (
    generate_summary,
    save_summary
)

# Import MCQ functions
from MCQGenerator import generate_mcqs


# Page configuration
st.set_page_config(
    page_title="AI Study Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 AI Study Assistant")


# Upload PDF
pdf = st.file_uploader(
    "Upload your PDF",
    type=["pdf"]
)


# Select operation
option = st.selectbox(
    "Select an operation",
    [
        "Summarizer",
        "MCQ Generator",
        "Flashcard Generator"
    ]
)


# Session state
if "flashcards" not in st.session_state:
    st.session_state.flashcards = []

if "card_index" not in st.session_state:
    st.session_state.card_index = 0


# Process PDF
if pdf is not None:

    reader = PdfReader(pdf)

    text = ""

    for page in reader.pages:
        text += (page.extract_text() or "") + "\n"

    st.success("PDF uploaded successfully!")

    st.write("Total pages:", len(reader.pages))

    st.write("Total characters:", len(text))


    # Generate button
    if st.button("Generate"):

        st.session_state.flashcards = []
        st.session_state.card_index = 0

        # Chunking
        chunk_size = 9000
        overlap = 200

        chunks = []
        start = 0

        while start < len(text):

            end = start + chunk_size
            chunk = text[start:end]

            if chunk.strip():
                chunks.append(chunk)

            if end >= len(text):
                break

            start = end - overlap

        if not chunks:
            st.error("No readable text found in PDF.")
            st.stop()

        st.write("Total chunks:", len(chunks))


        # -------------------------
        # SUMMARIZER
        # -------------------------

        if option == "Summarizer":

            results = generate_summary(chunks)

            file_path = save_summary(results)

            st.download_button(
                "Download Summary",
                data=file_path.read_bytes(),
                file_name=file_path.name,
                mime="application/x-ipynb+json"
            )


        # -------------------------
        # FLASHCARD GENERATOR
        # -------------------------

        elif option == "Flashcard Generator":

            cards = generate_flashcards(chunks)

            st.session_state.flashcards = cards

            if cards:
                save_flashcards(cards)

            else:
                st.error("No valid flashcards generated.")


        # -------------------------
        # MCQ GENERATOR
        # -------------------------

        elif option == "MCQ Generator":

            file_path = generate_mcqs(chunks)

            st.download_button(
                "Download MCQs",
                data=file_path.read_bytes(),
                file_name=file_path.name,
                mime="text/plain"
            )


# Interactive flashcard viewer
if option == "Flashcard Generator":

    display_flashcards()