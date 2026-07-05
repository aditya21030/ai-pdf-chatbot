import streamlit as st
import uuid
import os
import tempfile

from app.pdf_processor import extract_text_from_pdf, create_chunks
from app.rag import (
    create_embeddings,
    create_vector_store,
    search_chunks,
    generate_answer
)


st.set_page_config(
    page_title="AI PDF Chatbot",
    page_icon="📄",
    layout="centered"
)


# -------------------------
# Session State
# -------------------------

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pdf_ready" not in st.session_state:
    st.session_state.pdf_ready = False

if "pdf_info" not in st.session_state:
    st.session_state.pdf_info = None

if "chunks" not in st.session_state:
    st.session_state.chunks = []

if "index" not in st.session_state:
    st.session_state.index = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0


# -------------------------
# Header
# -------------------------

st.title("📄 AI PDF Chatbot")

st.caption(
    "Upload a PDF and ask questions about its content."
)


# -------------------------
# PDF Upload
# -------------------------

if not st.session_state.pdf_ready:

    uploaded_file = st.file_uploader(
        "Upload a PDF",
        type=["pdf"],
        key=f"pdf_uploader_{st.session_state.uploader_key}"
    )

    if uploaded_file is not None:

        if st.button(
            "Process PDF",
            type="primary",
            use_container_width=True
        ):

            with st.spinner(
                "Reading and processing your PDF..."
            ):

                temp_path = None

                try:
                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=".pdf"
                    ) as temp_file:

                        temp_file.write(
                            uploaded_file.getvalue()
                        )

                        temp_path = temp_file.name

                    # Extract text
                    pages = extract_text_from_pdf(
                        temp_path
                    )

                    # Create chunks
                    chunks = create_chunks(
                        pages
                    )

                    if not chunks:
                        st.error(
                            "No readable text was found in the PDF."
                        )
                        st.stop()

                    # Create embeddings
                    chunk_texts = [
                        chunk["text"]
                        for chunk in chunks
                    ]

                    embeddings = create_embeddings(
                        chunk_texts
                    )

                    # Create FAISS index
                    index = create_vector_store(
                        embeddings
                    )

                    # Save data in this Streamlit session
                    st.session_state.chunks = chunks
                    st.session_state.index = index
                    st.session_state.chat_history = []

                    st.session_state.pdf_ready = True

                    st.session_state.pdf_info = {
                        "filename": uploaded_file.name,
                        "pages": len(pages),
                        "chunks": len(chunks)
                    }

                    st.session_state.messages = []

                    st.rerun()

                except Exception as error:
                    st.error(
                        f"Failed to process PDF: {error}"
                    )

                finally:
                    if (
                        temp_path
                        and os.path.exists(temp_path)
                    ):
                        os.remove(temp_path)


# -------------------------
# PDF Ready Status
# -------------------------

if st.session_state.pdf_ready:

    pdf_info = st.session_state.pdf_info

    st.success("✅ PDF Ready")

    st.markdown(
        f"""
**📄 {pdf_info['filename']}**

{pdf_info['pages']} pages • {pdf_info['chunks']} chunks
"""
    )

    if st.button(
        "Upload New PDF",
        use_container_width=True
    ):

        st.session_state.session_id = str(
            uuid.uuid4()
        )

        st.session_state.pdf_ready = False
        st.session_state.pdf_info = None
        st.session_state.messages = []
        st.session_state.chunks = []
        st.session_state.index = None
        st.session_state.chat_history = []
        st.session_state.uploader_key += 1

        st.rerun()


st.divider()


# -------------------------
# Welcome Message
# -------------------------

if (
    st.session_state.pdf_ready
    and len(st.session_state.messages) == 0
):

    with st.chat_message("assistant"):

        st.markdown(
            """
Your PDF is ready. Ask me anything about the document.

For example:

• Summarize this document  
• What are the main topics?  
• Explain a specific concept  
• Find information from a particular section
"""
        )


# -------------------------
# Show Chat History
# -------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("sources"):

            st.caption(
                "📖 Sources: Pages "
                + ", ".join(
                    map(str, message["sources"])
                )
            )


# -------------------------
# Chat Input
# -------------------------

question = st.chat_input(
    "Ask a question about your PDF...",
    disabled=not st.session_state.pdf_ready
)


if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)


    with st.chat_message("assistant"):

        with st.spinner(
            "Searching the document..."
        ):

            try:
                # Improve retrieval for follow-up questions
                search_query = question

                if st.session_state.chat_history:

                    previous_question = (
                        st.session_state
                        .chat_history[-1]["question"]
                    )

                    search_query = (
                        previous_question
                        + " "
                        + question
                    )

                # Retrieve relevant chunks
                results = search_chunks(
                    search_query,
                    st.session_state.chunks,
                    st.session_state.index
                )

                # Generate answer
                answer = generate_answer(
                    question,
                    results,
                    st.session_state.chat_history
                )

                # Unique source pages
                sources = list(
                    dict.fromkeys(
                        chunk["page_number"]
                        for chunk in results
                    )
                )

                st.markdown(answer)

                if sources:

                    st.caption(
                        "📖 Sources: Pages "
                        + ", ".join(
                            map(str, sources)
                        )
                    )

                # Save backend-style chat history
                st.session_state.chat_history.append({
                    "question": question,
                    "answer": answer
                })

                # Save UI message
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

            except Exception as error:
                st.error(
                    f"Something went wrong: {error}"
                )