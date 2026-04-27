"""
Builds and queries a ChromaDB vector store from book_chunks.json.
Uses a multilingual sentence-transformer that handles Hindi well.
"""

import json
from pathlib import Path

import chromadb
from chromadb.utils import embedding_functions

CHUNKS_PATH = Path(__file__).parent / "book_chunks.json"
DB_PATH = Path(__file__).parent / "chroma_db"
COLLECTION_NAME = "jyotish_rog"

# paraphrase-multilingual-MiniLM works well for Hindi
EMBED_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"


def _get_collection():
    client = chromadb.PersistentClient(path=str(DB_PATH))
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=EMBED_MODEL)
    return client.get_or_create_collection(name=COLLECTION_NAME, embedding_function=ef)


def build_index():
    """Load chunks from JSON and upsert into ChromaDB. Safe to re-run."""
    if not CHUNKS_PATH.exists():
        raise FileNotFoundError(f"Run pdf_extractor.py first. Missing: {CHUNKS_PATH}")

    chunks = json.loads(CHUNKS_PATH.read_text(encoding="utf-8"))
    collection = _get_collection()

    existing = set(collection.get()["ids"])
    new_chunks = [c for c in chunks if c["id"] not in existing]

    if not new_chunks:
        print("Index already up-to-date.")
        return

    batch_size = 100
    for i in range(0, len(new_chunks), batch_size):
        batch = new_chunks[i: i + batch_size]
        collection.upsert(
            ids=[c["id"] for c in batch],
            documents=[c["text"] for c in batch],
            metadatas=[{"page": c["page"]} for c in batch],
        )
        print(f"Indexed {min(i + batch_size, len(new_chunks))}/{len(new_chunks)} chunks...")

    print(f"Done. Total in index: {collection.count()}")


def search(query: str, n_results: int = 5) -> list[dict]:
    """Return top-n relevant passages for the query."""
    collection = _get_collection()
    results = collection.query(query_texts=[query], n_results=n_results)
    passages = []
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        passages.append({"text": doc, "page": meta["page"]})
    return passages


if __name__ == "__main__":
    build_index()
