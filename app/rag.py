from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import os
import re

from groq import Groq
from dotenv import load_dotenv


load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

model = SentenceTransformer("all-MiniLM-L6-v2")


def create_embeddings(texts):
    embeddings = model.encode(
        texts,
        normalize_embeddings=True
    )

    return np.array(embeddings).astype("float32")


def create_vector_store(embeddings):
    dimension = embeddings.shape[1]

    # Cosine similarity:
    # normalized embeddings + inner product
    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    return index


def search_chunks(query, chunks, index, top_k=5):

    # -------------------------
    # 1. Semantic search
    # -------------------------

    query_embedding = model.encode(
        [query],
        normalize_embeddings=True
    )

    query_embedding = np.array(
        query_embedding
    ).astype("float32")

    scores, indices = index.search(
        query_embedding,
        top_k
    )

    semantic_results = []

    for i in indices[0]:
        if i != -1:
            semantic_results.append(chunks[i])


    # -------------------------
    # 2. Extract useful keywords
    # -------------------------

    stop_words = {
        "what", "is", "the", "a", "an",
        "of", "in", "on", "how", "why"
    }

    words = re.findall(
        r"[a-zA-Z0-9()]+",
        query.lower()
    )

    keywords = [
        word
        for word in words
        if word not in stop_words
    ]


    # -------------------------
    # 3. Score chunks by keywords
    # -------------------------

    keyword_results = []

    for chunk in chunks:
        text = chunk["text"].lower()

        keyword_score = sum(
            1 for keyword in keywords
            if keyword in text
        )

        if keyword_score > 0:
            keyword_results.append(
                (keyword_score, chunk)
            )


    # Higher keyword score first
    keyword_results.sort(
        key=lambda item: item[0],
        reverse=True
    )

    keyword_chunks = [
        chunk
        for score, chunk in keyword_results
    ]


    # -------------------------
    # 4. Combine results
    # -------------------------

    combined_results = (
        keyword_chunks + semantic_results
    )

    unique_results = []

    for chunk in combined_results:
        if chunk not in unique_results:
            unique_results.append(chunk)

    return unique_results[:top_k]


def generate_answer(query, retrieved_chunks, chat_history=None):

    if chat_history is None:
        chat_history = []

    context = "\n\n".join(
        f"Page {chunk['page_number']}:\n"
        f"{chunk['text']}"
        for chunk in retrieved_chunks
    )

    history_text = "\n".join(
        f"User: {message['question']}\n"
        f"Assistant: {message['answer']}"
        for message in chat_history[-5:]
    )

    prompt = f"""
You are an AI assistant answering questions about a PDF document.

Use the chat history only to understand follow-up questions.

Answer using only the provided PDF context.

If the answer is not present in the context, say exactly:
"I could not find the answer in the document."

Chat History:
{history_text}

PDF Context:
{context}

Current Question:
{query}

Answer:
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    return response.choices[0].message.content

def save_vector_store(index, file_path):
    faiss.write_index(index, file_path)


def load_vector_store(file_path):
    return faiss.read_index(file_path)