from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    HTTPException
)
from pydantic import BaseModel
import shutil
import os
import json

from app.pdf_processor import (
    extract_text_from_pdf,
    create_chunks
)

from app.rag import (
    create_embeddings,
    create_vector_store,
    search_chunks,
    generate_answer,
    save_vector_store,
    load_vector_store
)


app = FastAPI(
    title="AI PDF Chatbot API",
    description="Chat with PDF documents using RAG",
    version="1.0.0"
)


# Store active user sessions in memory
sessions = {}


class ChatRequest(BaseModel):
    session_id: str
    question: str


def get_session_paths(session_id):

    session_dir = os.path.join(
        "data",
        "vector_store",
        session_id
    )

    index_path = os.path.join(
        session_dir,
        "index.faiss"
    )

    chunks_path = os.path.join(
        session_dir,
        "chunks.json"
    )

    return session_dir, index_path, chunks_path


def load_session(session_id):

    # Return session if already loaded
    if session_id in sessions:
        return sessions[session_id]

    session_dir, index_path, chunks_path = (
        get_session_paths(session_id)
    )

    # Load saved session from disk
    if (
        os.path.exists(index_path)
        and os.path.exists(chunks_path)
    ):

        index = load_vector_store(index_path)

        with open(
            chunks_path,
            "r",
            encoding="utf-8"
        ) as json_file:
            chunks = json.load(json_file)

        sessions[session_id] = {
            "chunks": chunks,
            "index": index,
            "chat_history": []
        }

        return sessions[session_id]

    return None


@app.get("/")
def root():

    return {
        "message": "AI PDF Chatbot API is running"
    }


@app.post("/upload")
async def upload_pdf(
    session_id: str = Form(...),
    file: UploadFile = File(...)
):

    # Create PDF folder
    pdf_dir = os.path.join(
        "data",
        "pdfs",
        session_id
    )

    os.makedirs(
        pdf_dir,
        exist_ok=True
    )

    # Save uploaded PDF
    file_path = os.path.join(
        pdf_dir,
        file.filename
    )

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(
            file.file,
            buffer
        )

    # Extract text
    pages = extract_text_from_pdf(
        file_path
    )

    # Create chunks
    chunks = create_chunks(
        pages
    )

    if not chunks:
        raise HTTPException(
            status_code=400,
            detail="No readable text was found in the PDF."
        )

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

    # Store this user's data in memory
    sessions[session_id] = {
        "chunks": chunks,
        "index": index,
        "chat_history": []
    }

    # Get this user's storage paths
    session_dir, index_path, chunks_path = (
        get_session_paths(session_id)
    )

    os.makedirs(
        session_dir,
        exist_ok=True
    )

    # Save FAISS index
    save_vector_store(
        index,
        index_path
    )

    # Save chunks
    with open(
        chunks_path,
        "w",
        encoding="utf-8"
    ) as json_file:

        json.dump(
            chunks,
            json_file,
            ensure_ascii=False,
            indent=2
        )

    return {
        "filename": file.filename,
        "total_pages": len(pages),
        "total_chunks": len(chunks),
        "message": "PDF processed and saved successfully."
    }


@app.post("/chat")
def chat(request: ChatRequest):

    # Load only this user's session
    session = load_session(
        request.session_id
    )

    if session is None:
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF first."
        )

    chunks = session["chunks"]
    index = session["index"]
    chat_history = session["chat_history"]

    # Current question for retrieval
    search_query = request.question

    # Improve follow-up question retrieval
    if chat_history:

        previous_question = (
            chat_history[-1]["question"]
        )

        search_query = (
            previous_question
            + " "
            + request.question
        )

    # Retrieve relevant chunks
    results = search_chunks(
        search_query,
        chunks,
        index
    )

    # Generate answer
    answer = generate_answer(
        request.question,
        results,
        chat_history
    )

    # Save conversation
    chat_history.append({
        "question": request.question,
        "answer": answer
    })

    return {
        "question": request.question,
        "answer": answer,
        "sources": list(
            dict.fromkeys(
                chunk["page_number"]
                for chunk in results
            )
        )
    }