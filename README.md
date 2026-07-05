# 📄 AI PDF Chatbot

An intelligent PDF question-answering system built using Retrieval-Augmented Generation (RAG).

Users can upload a PDF document and ask questions about its content. The application retrieves the most relevant sections from the document and uses an LLM to generate context-aware answers with source page references.

## ✨ Features

- Upload and process PDF documents
- Extract text page by page
- Split document text into searchable chunks
- Generate semantic embeddings
- Store and search vectors using FAISS
- Hybrid semantic and keyword retrieval
- Generate answers using an LLM
- Display source page references
- Support conversational follow-up questions
- Maintain chat history
- Persistent vector storage
- Separate sessions for multiple users
- Clean Streamlit chat interface

## 🧠 How It Works

The application uses a Retrieval-Augmented Generation pipeline:

```text
PDF Upload
    ↓
Text Extraction
    ↓
Text Chunking
    ↓
Embedding Generation
    ↓
FAISS Vector Storage
    ↓
User Question
    ↓
Hybrid Retrieval
    ↓
Relevant PDF Context
    ↓
LLM Answer Generation
    ↓
Answer + Source Pages
```

## 🏗️ Architecture

```text
User
  ↓
Streamlit Frontend
  ↓
FastAPI Backend
  ↓
PDF Processing
  ↓
Sentence Transformer Embeddings
  ↓
FAISS Vector Search
  ↓
Relevant Document Chunks
  ↓
Groq LLM
  ↓
Answer with Source Pages
```

## 🛠️ Tech Stack

### Backend

- Python
- FastAPI
- Uvicorn

### RAG and AI

- Sentence Transformers
- all-MiniLM-L6-v2
- FAISS
- Groq API
- Llama 3.1 8B Instant

### PDF Processing

- PyPDF

### Frontend

- Streamlit
- Requests

## 📁 Project Structure

```text
AI-PDF-CHATBOT/
│
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── main.py
│   ├── pdf_processor.py
│   └── rag.py
│
├── data/
│   ├── pdfs/
│   │   └── .gitkeep
│   │
│   └── vector_store/
│       └── .gitkeep
│
├── frontend.py
├── .env
├── .gitignore
├── README.md
└── requirements.txt
```

## 🔍 RAG Pipeline

### 1. PDF Processing

The uploaded PDF is saved and its text is extracted page by page.

### 2. Text Chunking

The extracted text is divided into smaller chunks while preserving page numbers.

### 3. Embedding Generation

Each text chunk is converted into a vector embedding using:

```text
all-MiniLM-L6-v2
```

The embeddings are normalized for cosine similarity search.

### 4. Vector Storage

The embeddings are stored in a FAISS index for fast similarity search.

### 5. Hybrid Retrieval

The application combines:

- Semantic vector search
- Keyword-based search

This improves retrieval accuracy for both conceptual and exact-term questions.

### 6. Answer Generation

The most relevant chunks are provided to the LLM as context.

The model generates an answer based on the retrieved document content.

### 7. Source References

The API returns the page numbers used to retrieve the answer.

## 💾 Persistent Vector Storage

The application saves processed document data to disk:

```text
index.faiss
chunks.json
```

This allows the application to restore the vector index without processing the same PDF again after a server restart.

## 👥 Multi-User Session Support

Each user receives a unique session ID.

User data is stored separately:

```text
data/vector_store/
└── session_id/
    ├── index.faiss
    └── chunks.json
```

This prevents one user's PDF data from interfering with another user's session.

## 🚀 Local Setup

### 1. Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
cd AI-PDF-CHATBOT
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Activate it on macOS or Linux:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Create the Environment File

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Never commit the `.env` file to GitHub.

### 5. Start the FastAPI Backend

```bash
python -m uvicorn app.main:app --reload
```

The API will run locally on port `8000`.

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Start the Streamlit Frontend

Open another terminal, activate the virtual environment, and run:

```bash
python -m streamlit run frontend.py
```

The frontend will run locally on port `8501`.

## 🔌 API Endpoints

### GET /

Checks whether the API is running.

### POST /upload

Uploads and processes a PDF document.

The request includes:

```text
session_id
file
```

The endpoint:

- Saves the PDF
- Extracts text
- Creates chunks
- Generates embeddings
- Creates the FAISS index
- Saves the vector store

### POST /chat

Answers questions about the uploaded PDF.

Example request:

```json
{
  "session_id": "unique-session-id",
  "question": "What is the time complexity of linear search?"
}
```

Example response:

```json
{
  "question": "What is the time complexity of linear search?",
  "answer": "According to the PDF context on Page 10, the time complexity of Linear Search is O(n).",
  "sources": [
    10,
    5,
    12,
    4
  ]
}
```

## 🔐 Environment Variables

The project requires:

```env
GROQ_API_KEY=your_api_key
```

The `.env` file is excluded from Git using `.gitignore`.

## 📌 Current Limitations

- Supports one active PDF per session
- Chat history is stored in memory
- Scanned PDFs without extractable text require OCR
- Generated session files are stored locally

## 🔮 Future Improvements

- OCR support for scanned PDFs
- Multiple PDFs per session
- Persistent chat history
- User authentication
- Better document management
- Improved citation accuracy
- Cloud-based vector storage
- Docker support
- Production deployment

## 📜 License

This project is built for learning, experimentation, and portfolio demonstration.