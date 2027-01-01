import streamlit as st
import ollama
import json
from pathlib import Path


# Generate flashcards
def generate_flashcards(chunks):

    cards = []

    progress = st.progress(0)

    for i, chunk in enumerate(chunks):

        prompt = f"""
        Generate 5 study flashcards.

        Use only the provided text.
        Focus on important concepts,
        definitions and formulas.

        Keep questions and answers short.

        Return ONLY a JSON object:

        {{
            "flashcards": [
                {{
                    "question": "Question here",
                    "answer": "Answer here"
                }}
            ]
        }}

        Text:
        {chunk}
        """

        with st.spinner(
            f"Generating flashcards {i+1}/{len(chunks)}"
        ):

            response = ollama.chat(
                model="qwen2.5:1.5b",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                format="json",
                options={
                    "num_predict": 512
                }
            )

            result = response["message"]["content"]

            try:
                data = json.loads(result)

                for card in data["flashcards"]:

                    if "question" in card and "answer" in card:
                        cards.append(card)

            except (json.JSONDecodeError, KeyError, TypeError):

                st.warning(
                    f"Could not read chunk {i+1}"
                )

        progress.progress((i+1) / len(chunks))

    return cards


# Save flashcards
def save_flashcards(cards):

    folder = Path("FlashcardOP")
    folder.mkdir(exist_ok=True)

    number = 1

    while (folder / f"FlashcardOP{number}.txt").exists():
        number += 1

    file_path = folder / f"FlashcardOP{number}.txt"

    content = ""

    for i, card in enumerate(cards):

        content += f"Flashcard {i+1}\n"
        content += f"Question: {card['question']}\n"
        content += f"Answer: {card['answer']}\n\n"

    file_path.write_text(content, encoding="utf-8")

    st.success(f"Saved: {file_path}")

    st.download_button(
        "Download Flashcards",
        content,
        file_name=file_path.name
    )


# Interactive flashcard viewer
def display_flashcards():

    cards = st.session_state.flashcards

    if not cards:
        return

    st.divider()
    st.header("Flashcard Practice")

    index = st.session_state.card_index

    st.write(f"Card {index+1} of {len(cards)}")

    st.progress((index+1) / len(cards))

    with st.container(border=True):

        st.subheader("Question")

        st.write(cards[index]["question"])

        with st.expander("Show Answer"):

            st.write(cards[index]["answer"])

    col1, col2 = st.columns(2)

    with col1:

        if st.button("Previous", disabled=index == 0):

            st.session_state.card_index -= 1
            st.rerun()

    with col2:

        if st.button(
            "Next",
            disabled=index == len(cards)-1
        ):

            st.session_state.card_index += 1
            st.rerun()