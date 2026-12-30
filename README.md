# Mozart AI Learning Assistant

An AI-powered learning assistant designed to help users understand the Mozart platform through document-based question answering and workflow explanations.

## Overview

Mozart AI Learning Assistant uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from PDF documents and generate context-aware responses using a Large Language Model.

## Key Features

- Ask questions about Mozart platform documentation.
- Retrieve relevant information from uploaded PDF documents.
- Generate beginner-friendly explanations.
- Provide workflow-based answers with Mermaid diagrams.
- Display relevant source documents and page references.

## Technology Stack

**Backend:** Python, FastAPI

**AI & LLM:** Gemini API, Large Language Models

**Embeddings:** Sentence Transformers, all-MiniLM-L6-v2

**Vector Database:** ChromaDB

**Document Processing:** PyMuPDF, text extraction and chunking

**Frontend:** HTML, CSS, JavaScript

## RAG Architecture

1. **Document Loading:** Extract text from PDF documents using PyMuPDF.
2. **Text Chunking:** Divide extracted text into smaller overlapping chunks.
3. **Embedding Generation:** Convert text chunks into numerical vector representations using Sentence Transformers.
4. **Vector Storage:** Store embeddings and metadata in ChromaDB.
5. **Retrieval:** Find relevant document chunks based on the user's question.
6. **Response Generation:** Pass retrieved context to Gemini to generate an answer.

## Project Structure

```text
mozart-ai-learning-assistant/
├── app.py
├── index.html
├── script.js
├── style.css
├── test_llm.py
├── requirements.txt
└── rag/
    ├── __init__.py
    ├── document_loader.py
    ├── embedding_model.py
    ├── ingest.py
    ├── llm.py
    ├── retriever.py
    ├── text_chunker.py
    └── vector_store.py
```

## Setup

1. Clone the repository.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Configure your Gemini API key in a local `.env` file:

```env
GEMINI_API_KEY=your_api_key
```

4. Add authorized PDF documents to the configured knowledge-base folder.
5. Run document ingestion and start the FastAPI application.

```bash
python -m uvicorn app:app --reload
```

## Learning Outcomes

Built practical understanding of document processing, semantic search, vector embeddings, vector databases, API integration, and Retrieval-Augmented Generation.

---

**Project:** Mozart AI Learning Assistant  
**Category:** AI / Generative AI / RAG
