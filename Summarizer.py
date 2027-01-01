import streamlit as st
import ollama
import nbformat
from pathlib import Path


# Generate summary
def generate_summary(chunks):

    results = []

    progress = st.progress(0)

    for i, chunk in enumerate(chunks):

        prompt = f"""
        Summarize the following text
        in simple bullet points.

        Explain the important concepts
        in easy language.

        Text:
        {chunk}
        """

        with st.spinner(
            f"Summarizing chunk {i+1}/{len(chunks)}"
        ):

            response = ollama.chat(
                model="qwen2.5:1.5b",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            chunk_summary = response["message"]["content"]

            results.append(chunk_summary)

            st.markdown(f"### Summary {i+1}")
            st.markdown(chunk_summary)

        progress.progress((i+1) / len(chunks))

    return results


# Save summary as Jupyter Notebook
def save_summary(results):

    notebook = nbformat.v4.new_notebook()

    notebook.cells.append(
        nbformat.v4.new_markdown_cell("# PDF Summary")
    )

    for i, result in enumerate(results):

        notebook.cells.append(
            nbformat.v4.new_markdown_cell(
                f"## Summary {i+1}\n\n{result}"
            )
        )

    folder = Path("SummeryOP")
    folder.mkdir(parents=True, exist_ok=True)

    number = 1

    while (folder / f"SummeryOP{number}.ipynb").exists():
        number += 1

    file_path = folder / f"SummeryOP{number}.ipynb"

    with open(file_path, "w", encoding="utf-8") as f:
        nbformat.write(notebook, f)

    st.success(f"Summary saved: {file_path}")

    return file_path