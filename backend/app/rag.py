import google.generativeai as genai
import os
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

# -----------------------------
# Global in-memory storage
# -----------------------------
vector_index = None
stored_chunks = []

# -----------------------------
# Configure Gemini API
# -----------------------------
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    print("WARNING: GEMINI_API_KEY is not set. RAG generation will fail or fallback.")

# -----------------------------
# Load embedding model once
# -----------------------------
print("Loading SentenceTransformer model...")
model = SentenceTransformer("all-MiniLM-L6-v2")
print("Model loaded successfully.")


# -----------------------------
# Text Chunking
# -----------------------------
def chunk_text(text: str, chunk_size=300, overlap=50) -> list[str]:
    """
    Splits text into overlapping chunks.
    Chunking improves retrieval accuracy and efficiency.
    """
    words = text.split()
    chunks = []

    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i : i + chunk_size])
        chunks.append(chunk)

    return chunks


# -----------------------------
# Build FAISS Vector Store
# -----------------------------
def build_vector_store(text: str):
    """
    Cleans text, creates embeddings, and stores them in FAISS.
    """
    global vector_index, stored_chunks

    print(f"DEBUG: build_vector_store called with text length: {len(text)}")
    print("Chunking text...")
    chunks = chunk_text(text)
    print(f"DEBUG: Generated {len(chunks)} raw chunks.")

    # -----------------------------
    # FILTER LOW-QUALITY / FOOTER CHUNKS
    # -----------------------------
    clean_chunks = []
    for chunk in chunks:
        lower = chunk.lower()

        if len(chunk) < 120:
            continue

        if any(x in lower for x in [
            "all rights reserved",
            "follow us",
            "contact",
            "helpline",
            "visitor counter",
            "social media",
            "youtube",
            "facebook",
            "instagram",
            "powered by",
            "quick links",
            "copyright",
            "skip to main content",
            "government of maharashtra",
            "sr.no",
            "course name",
            "published date",
            "download",
            "notice no"
        ]):
            continue

        clean_chunks.append(chunk)

    print(f"DEBUG: {len(clean_chunks)} chunks remain after filtering.")

    if not clean_chunks:
        print("No valid chunks found after filtering.")
        return

    stored_chunks = clean_chunks

    # -----------------------------
    # Create embeddings
    # -----------------------------
    print(f"Generating embeddings for {len(stored_chunks)} chunks...")
    embeddings = model.encode(stored_chunks)

    # -----------------------------
    # Build FAISS index
    # -----------------------------
    dimension = embeddings.shape[1]
    vector_index = faiss.IndexFlatL2(dimension)
    vector_index.add(np.array(embeddings).astype("float32"))

    print(f"Vector store built successfully with {vector_index.ntotal} vectors.")


# -----------------------------
# Search FAISS
# -----------------------------
def search_vector_store(query: str, k=5) -> list[str]:
    """
    Retrieves top-k relevant chunks from FAISS.
    """
    global vector_index, stored_chunks

    if vector_index is None or not stored_chunks:
        return []

    query_embedding = model.encode([query])
    distances, indices = vector_index.search(
        np.array(query_embedding).astype("float32"), k
    )

    results = [
        stored_chunks[i]
        for i in indices[0]
        if 0 <= i < len(stored_chunks)
    ]

    return results


# -----------------------------
# Answer Question (RAG)
# -----------------------------
def answer_question(question: str, chat_history: list) -> str:
    """
    Answers questions using retrieved website content + Google Gemini.
    """

    if vector_index is None or not stored_chunks:
        print("DEBUG: Vector store is empty.")
        return "Please submit a website URL to the chatbot first to build the knowledge base."

    # 1. Retrieve most relevant chunks
    relevant_chunks = search_vector_store(question, k=5)
    
    if not relevant_chunks:
         print("DEBUG: No relevant chunks found by FAISS.")
         return "Answer not available in the provided website."

    print(f"DEBUG: Retrieved {len(relevant_chunks)} chunks.")
    for i, chuck in enumerate(relevant_chunks):
        print(f"DEBUG Chunk {i}: {chuck[:100]}...")

    context_text = "\n\n".join(relevant_chunks)

    # 2. Check API Key
    if not GEMINI_API_KEY:
        return f"[Error: GEMINI_API_KEY not set] Retrieved Context: {context_text[:200]}..."

    # 3. Call Gemini API
    try:
        model_gemini = genai.GenerativeModel('gemini-pro')
        
        prompt = f"""You are a helpful AI assistant responsible for answering questions based on the provided website context.
        
Context:
{context_text}

Question:
{question}

Instructions:
- Answer the specific question clearly and concisely using only the provided context.
- If the answer is not in the context, state "Answer not available in the provided website."
- Do not make up information.
- Format the answer nicely (e.g. use bullet points if listing items).
"""
        response = model_gemini.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Gemini API Error: {e}")
        return "I encountered an error generating the response. Please check the backend logs."
