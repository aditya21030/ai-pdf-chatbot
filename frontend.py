import streamlit as st
import requests
import uuid


API_URL = "http://127.0.0.1:8000"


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

                files = {
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        "application/pdf"
                    )
                }

                form_data = {
                    "session_id": st.session_state.session_id
                }

                try:
                    response = requests.post(
                        f"{API_URL}/upload",
                        files=files,
                        data=form_data,
                        timeout=300
                    )

                    if response.status_code == 200:

                        data = response.json()

                        st.session_state.pdf_ready = True

                        st.session_state.pdf_info = {
                            "filename": data["filename"],
                            "pages": data["total_pages"],
                            "chunks": data["total_chunks"]
                        }

                        st.session_state.messages = []

                        st.rerun()

                    else:
                        st.error(
                            response.json().get(
                                "detail",
                                "Failed to process PDF."
                            )
                        )

                except requests.exceptions.ConnectionError:
                    st.error(
                        "Cannot connect to the FastAPI server."
                    )

                except requests.exceptions.Timeout:
                    st.error(
                        "PDF processing took too long."
                    )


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

        # Create a completely new backend session
        st.session_state.session_id = str(
            uuid.uuid4()
        )

        st.session_state.pdf_ready = False
        st.session_state.pdf_info = None
        st.session_state.messages = []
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
                response = requests.post(
                    f"{API_URL}/chat",
                    json={
                        "session_id": st.session_state.session_id,
                        "question": question
                    },
                    timeout=120
                )

                if response.status_code == 200:

                    data = response.json()

                    answer = data["answer"]
                    sources = data["sources"]

                    st.markdown(answer)

                    if sources:

                        st.caption(
                            "📖 Sources: Pages "
                            + ", ".join(
                                map(str, sources)
                            )
                        )

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })

                else:

                    st.error(
                        response.json().get(
                            "detail",
                            "Something went wrong."
                        )
                    )

            except requests.exceptions.ConnectionError:

                st.error(
                    "Cannot connect to the FastAPI server."
                )

            except requests.exceptions.Timeout:

                st.error(
                    "The response took too long."
                )