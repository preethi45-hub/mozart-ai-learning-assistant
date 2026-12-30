
import chromadb
from pathlib import Path

# Location where the vector database will be stored
DB_PATH = Path("knowledge_base/processed/chroma_db")
DB_PATH.mkdir(parents=True, exist_ok=True)

# Create a persistent ChromaDB client
client = chromadb.PersistentClient(path=str(DB_PATH))

# Create or access our knowledge collection
collection = client.get_or_create_collection(
    name="mozart_knowledge"
)


def store_chunks(chunks, embeddings, source_name):
    """Store document chunks, embeddings, and source details."""

    ids = [
        f"{source_name}_chunk_{i}"
        for i in range(len(chunks))
    ]

    collection.upsert(
        ids=ids,
        documents=[chunk["text"] for chunk in chunks],
        embeddings=embeddings.tolist(),
        metadatas=[
            {
                "source": source_name,
                "page": chunk["page"]
            }
            for chunk in chunks
        ]
    )

    return len(ids)


def search_similar_chunks(query_embedding, n_results=3):
    """Find the most relevant document chunks."""

    total = collection.count()

    if total == 0:
        return []

    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=min(n_results, total)
    )

    return results
