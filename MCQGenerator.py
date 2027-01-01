import streamlit as st
import ollama
from pathlib import Path


# Generate MCQs
def generate_mcqs(chunks):

    # Create output folder
    folder = Path("mcqOP")
    folder.mkdir(parents=True, exist_ok=True)

    # Find next available file number
    number = 1

    while (folder / f"mcqOP{number}.txt").exists():
        number += 1

    file_path = folder / f"mcqOP{number}.txt"

    progress = st.progress(0)

    results = []

    # Generate MCQs for every chunk
    with open(file_path, "x", encoding="utf-8") as file:

        for i, chunk in enumerate(chunks):

            prompt = f"""
            Generate 2 multiple-choice questions.

            Instructions:
            - Use only the provided text.
            - Give four options for each question.
            - Only one option should be correct.
            - Mention the correct answer.
            - Give a short explanation.
            - Focus on important concepts.

            Format:

            Question 1:
            A)
            B)
            C)
            D)
            Correct Answer:
            Explanation:

            Question 2:
            A)
            B)
            C)
            D)
            Correct Answer:
            Explanation:

            Text:
            {chunk}
            """

            with st.spinner(
                f"Generating MCQs {i+1}/{len(chunks)}"
            ):

                response = ollama.chat(
                    model="qwen2.5:1.5b",
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    think=False
                )

                mcqs = response["message"]["content"]

                results.append(mcqs)

                # Display MCQs
                st.markdown(f"### MCQ Set {i+1}")
                st.markdown(mcqs)

                # Save immediately
                file.write(f"\n===== CHUNK {i+1} =====\n")
                file.write(mcqs + "\n")
                file.flush()

            progress.progress((i+1) / len(chunks))

    st.success(f"MCQs saved: {file_path}")

    return file_path