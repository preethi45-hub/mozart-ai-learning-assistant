
from rag.embedding_model import generate_embeddings
from rag.vector_store import search_similar_chunks


def retrieve_relevant_chunks(question, top_k=10):
    """
    Retrieve relevant chunks and preserve ChromaDB distances.
    Lower distance generally indicates a closer match.
    """

    question_embedding = generate_embeddings([question])[0]

    results = search_similar_chunks(
        question_embedding,
        n_results=top_k
    )

    retrieved_chunks = []

    if not results or not results.get("documents"):
        return retrieved_chunks

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results.get("distances", [[]])[0]

    for i, document in enumerate(documents):
        metadata = metadatas[i]

        distance = distances[i] if i < len(distances) else None

        retrieved_chunks.append({
            "text": document,
            "source": metadata["source"],
            "page": metadata["page"],
            "distance": distance
        })

    return retrieved_chunks


if __name__ == "__main__":

    question = "What is Mozart Fire Quote Pro and what does it do?"

    chunks = retrieve_relevant_chunks(question)

    print("\nQUESTION:", question)
    print("\nRETRIEVED CHUNKS:", len(chunks))

    for i, chunk in enumerate(chunks, start=1):
        print("\n" + "=" * 60)
        print("RANK:", i)
        print("SOURCE:", chunk["source"])
        print("PAGE:", chunk["page"])
        print("DISTANCE:", chunk["distance"])
        print("CONTENT:", chunk["text"][:700])
