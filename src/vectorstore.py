import pickle
from pathlib import Path

import faiss
import numpy as np
from fastembed import TextEmbedding

from src.loader import load_and_chunk

BASE_DIR = Path(__file__).resolve().parent.parent
INDEX_DIR = BASE_DIR / "index_store"
INDEX_FILE = INDEX_DIR / "faiss.index"
CHUNKS_FILE = INDEX_DIR / "chunks.pkl"

EMBED_MODEL = "BAAI/bge-small-en-v1.5"

_embedder = None


def get_embedder():
    """Load the embedding model only once."""
    global _embedder
    if _embedder is None:
        _embedder = TextEmbedding(model_name=EMBED_MODEL)
    return _embedder


def embed_texts(texts):
    """Convert a list of texts into a normalized float32 matrix."""
    vectors = np.array(list(get_embedder().embed(texts)), dtype="float32")
    faiss.normalize_L2(vectors)
    return vectors


def build_index():
    """Read the PDF, create embeddings, build the FAISS index and save it."""
    chunks = load_and_chunk()
    vectors = embed_texts([c["text"] for c in chunks])

    index = faiss.IndexFlatIP(vectors.shape[1])  # cosine similarity
    index.add(vectors)

    INDEX_DIR.mkdir(exist_ok=True)
    faiss.write_index(index, str(INDEX_FILE))
    with open(CHUNKS_FILE, "wb") as f:
        pickle.dump(chunks, f)

    return index, chunks


def load_index():
    """Load the saved index, or build it if it doesn't exist yet."""
    if INDEX_FILE.exists() and CHUNKS_FILE.exists():
        index = faiss.read_index(str(INDEX_FILE))
        with open(CHUNKS_FILE, "rb") as f:
            chunks = pickle.load(f)
        return index, chunks
    return build_index()


def search(query, index, chunks, top_k=4):
    """Return the top_k most relevant chunks with their similarity scores."""
    query_vec = embed_texts([query])
    scores, ids = index.search(query_vec, top_k)

    results = []
    for score, i in zip(scores[0], ids[0]):
        if i == -1:
            continue
        results.append({
            "text": chunks[i]["text"],
            "page": chunks[i]["page"],
            "score": float(score),
        })
    return results


if __name__ == "__main__":
    print("Building index... (the first run downloads a small model, please wait)")
    index, chunks = build_index()
    print(f"Index built with {index.ntotal} chunks.\n")

    test_questions = [
        "How long is the prompt-writing task?",
        "Who can appear in the NSCT?",
        "What is the capital of France?",
    ]
    for q in test_questions:
        print(f"Q: {q}")
        for r in search(q, index, chunks, top_k=2):
            print(f"  Page {r['page']} | score {r['score']:.3f}")
            print(f"  {r['text'][:150].replace(chr(10), ' ')}...")
        print()