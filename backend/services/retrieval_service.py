
from backend.services.embedding_service import create_embeddings
from backend.services.vector_store import search_code


def retrieve_relevant_code(query, n_results=3):

    query_chunk = [
        {
            "content": query,
            "metadata": {
                "repository": "query",
                "type": "query",
                "name": "search_query",
                "file_path": "query",
                "language": "python"
            }
        }
    ]

    embedded_query = create_embeddings(query_chunk)

    if not embedded_query:
        return []

    query_embedding = embedded_query[0]["embedding"]

    results = search_code(
        query_embedding,
        n_results=n_results
    )

    retrieved_items = []

    if not results["documents"]:
        return []

    for index, document in enumerate(results["documents"][0]):

        retrieved_items.append({
            "content": document,
            "metadata": results["metadatas"][0][index],
            "distance": results["distances"][0][index]
        })

    return retrieved_items
