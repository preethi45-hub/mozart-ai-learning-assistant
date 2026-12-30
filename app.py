
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from rag.retriever import retrieve_relevant_chunks
from rag.llm import generate_answer


# Create the FastAPI application
app = FastAPI(
    title="Mozart AI Learning Assistant",
    description="Backend for the Mozart intern learning chatbot",
    version="1.0"
)


# Allow our frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Define the question format
class ChatRequest(BaseModel):
    question: str


# Homepage API
@app.get("/")
def home():
    return {
        "message": "Mozart AI Learning Assistant backend is running!"
    }


# Chat API - RAG + Gemini
@app.post("/chat")
def chat(request: ChatRequest):

    question = request.question.strip()

    if not question:
        return {
            "answer": "Please enter a question."
        }

    # Step 1: Retrieve relevant information from ChromaDB
    chunks = retrieve_relevant_chunks(question)

    # Step 2: Check whether relevant information was found
    if not chunks:
        return {
            "question": question,
            "answer": "I couldn't find relevant information in the available documents. Please try another question.",
            "sources": []
        }

    # Step 3: Prepare document context for Gemini
    context = "\n\n".join(
        f"Source: {chunk['source']}\n"
        f"Page: {chunk['page']}\n"
        f"Content: {chunk['text']}"
        for chunk in chunks
    )

    # Step 4: Generate an answer using Gemini
    answer = generate_answer(question, context)

    # Step 5: Collect source references
    sources = []

    for chunk in chunks:
        source = {
            "document": chunk["source"],
            "page": chunk["page"]
        }

        if source not in sources:
            sources.append(source)

    # Step 6: Return the answer and sources
    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }
