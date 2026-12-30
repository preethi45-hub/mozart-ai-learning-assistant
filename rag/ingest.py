
from pathlib import Path

from rag.document_loader import extract_text_from_pdf
from rag.text_chunker import split_text_into_chunks
from rag.embedding_model import generate_embeddings
from rag.vector_store import store_chunks

DOCUMENTS_FOLDER = Path("knowledge_base/documents")


def ingest_pdf(pdf_path):
    print(f"\nProcessing: {pdf_path.name}")

    pages = extract_text_from_pdf(pdf_path)
    print(f"Pages extracted: {len(pages)}")

    chunks = split_text_into_chunks(pages)
    print(f"Chunks created: {len(chunks)}")

    if not chunks:
        print("No readable text found. Skipping.")
        return

    texts = [chunk["text"] for chunk in chunks]
    embeddings = generate_embeddings(texts)

    stored_count = store_chunks(
        chunks,
        embeddings,
        pdf_path.name
    )

    print(f"Chunks stored: {stored_count}")


def ingest_all_pdfs():
    pdf_files = sorted(DOCUMENTS_FOLDER.glob("*.pdf"))

    if not pdf_files:
        print("No PDF files found.")
        return

    print(f"Found {len(pdf_files)} PDF files.")

    for pdf_path in pdf_files:
        try:
            ingest_pdf(pdf_path)
        except Exception as error:
            print(f"Error processing {pdf_path.name}: {error}")

    print("\nAll PDF ingestion attempts completed!")


if __name__ == "__main__":
    ingest_all_pdfs()

