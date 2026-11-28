
from sentence_transformers import SentenceTransformer


embedding_model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)


def create_embeddings(chunks):

    if not chunks:
        return []

    texts = [
        chunk["content"]
        for chunk in chunks
    ]

    vectors = embedding_model.encode(
        texts,
        convert_to_numpy=True
    )

    embedded_chunks = []

    for chunk, vector in zip(chunks, vectors):

        embedded_chunks.append({
            "content": chunk["content"],
            "metadata": chunk["metadata"],
            "embedding": vector.tolist()
        })

    return embedded_chunks
