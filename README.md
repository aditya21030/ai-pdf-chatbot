# 📄 AI PDF Chatbot

An intelligent PDF question-answering system built using Retrieval-Augmented Generation (RAG). Upload a PDF, ask questions about its content, and receive context-aware answers with source page references.

## 🚀 Live Demo

🔗 [Try the AI PDF Chatbot](https://ai-pdf-chatbot-aditya21030.streamlit.app/)

## ✨ Features

- Upload and process PDF documents
- Ask natural language questions about the PDF
- Semantic search using vector embeddings
- Hybrid retrieval using semantic and keyword search
- Context-aware answers using RAG
- Follow-up question support with chat history
- Source page references for generated answers
- Interactive chat interface
- FastAPI backend with REST API endpoints
- Streamlit web application
- Live deployment through Streamlit Community Cloud

## 🧠 How It Works

The application follows a Retrieval-Augmented Generation pipeline:

```text
PDF Upload
    ↓
Text Extraction
    ↓
Text Chunking
    ↓
Sentence Transformer Embeddings
    ↓
FAISS Vector Store
    ↓
Semantic + Keyword Retrieval
    ↓
Relevant PDF Context
    ↓
Groq LLM
    ↓
Context-Aware Answer with Source Pages
```

## 🏗️ Architecture

```text
                    ┌─────────────────────┐
                    │     PDF Document    │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   Text Extraction   │
                    │     & Chunking      │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Sentence Transformer│
                    │     Embeddings      │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   FAISS Vector DB   │
                    └──────────┬──────────┘
                               │
                  User Query ──┤
                               ▼
                    ┌─────────────────────┐
                    │   Hybrid Retrieval  │
                    │ Semantic + Keyword  │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   Relevant Context  │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │      Groq LLM       │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Answer + Source Pages│
                    └─────────────────────┘
```

## 🛠️ Tech Stack

### AI and RAG

- Python
- Retrieval-Augmented Generation (RAG)
- Sentence Transformers
- `all-MiniLM-L6-v2`
- FAISS
- Groq LLM

### Backend

- FastAPI
- Uvicorn
- Pydantic

### Frontend

- Streamlit

### PDF Processing

- PyMuPDF

### Deployment

- GitHub
- Streamlit Community Cloud

## 🔍 RAG Pipeline

### 1. PDF Processing

The uploaded PDF is processed and its text is extracted page by page.

### 2. Text Chunking

The extracted text is divided into smaller chunks while preserving page information.

### 3. Embedding Generation

Each chunk is converted into a numerical vector using the `all-MiniLM-L6-v2` Sentence Transformer model.

### 4. Vector Storage

The generated embeddings are stored in a FAISS vector index for efficient similarity search.

### 5. Hybrid Retrieval

When a user asks a question, the system combines:

- Semantic search using cosine similarity
- Keyword-based search

This improves retrieval accuracy for both conceptual and exact-term questions.

### 6. Answer Generation

The most relevant chunks are sent to the Groq LLM as context. The model generates an answer using only the retrieved document content.

### 7. Source References

The application displays the PDF page numbers used to retrieve the answer.

## 💬 Follow-Up Questions

The chatbot maintains conversation history to understand follow-up questions.

Example:

```text
User: What is the time complexity of linear search?

Assistant: According to the PDF context on Page 10,
the time complexity of Linear Search is O(n).

User: Why?

Assistant: Because linear search may need to examine
each element one by one in the worst case.
```

## 📁 Project Structure

```text
ai-pdf-chatbot/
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
├── .streamlit/
│   └── config.toml
│
├── frontend.py
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Local Setup

### 1. Clone the Repository

```bash
git clone https://github.com/aditya21030/ai-pdf-chatbot.git
cd ai-pdf-chatbot
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

macOS/Linux:

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Create a `.env` File

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

### 6. Run the Streamlit Application

```bash
python -m streamlit run frontend.py
```

Open:

```text
http://localhost:8501
```

## ⚡ FastAPI Backend

The project also includes a FastAPI backend.

Run the API using:

```bash
python -m uvicorn app.main:app --reload
```

Open the Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

## 🔌 API Endpoints

### Upload and Process PDF

```http
POST /upload
```

Uploads a PDF, extracts its content, creates embeddings, and builds the vector store.

### Ask a Question

```http
POST /chat
```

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

The application requires:

```env
GROQ_API_KEY=your_groq_api_key
```

Never commit your `.env` file or API keys to GitHub.

## 🌐 Deployment

The live application is deployed directly from this GitHub repository using Streamlit Community Cloud.

The deployed Streamlit application runs the RAG pipeline directly, while the project also maintains a separate FastAPI backend for API-based usage and local development.

## 🔮 Future Improvements

- Support multiple PDF documents
- Add OCR for scanned PDFs
- Add persistent conversation history
- Add document collections
- Add user authentication
- Improve retrieval with reranking
- Add support for additional file formats
- Add Docker support
- Deploy the FastAPI backend independently
- Add streaming responses

## 👨‍💻 Author

**Aditya Jain**

GitHub: [aditya21030](https://github.com/aditya21030)

## ⭐ Support

If you found this project useful, consider giving the repository a star.