
from backend.services.embedding_service import create_embeddings
from backend.services.vector_store import search_code


def retrieve_relevant_code(
    query,
    n_results=5,
    max_distance=1.50,
    repository=None
):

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
        n_results=n_results,
        repository=repository
    )

    retrieved_items = []

    if not results["documents"] or not results["documents"][0]:
        return []

    for index, document in enumerate(results["documents"][0]):

        distance = results["distances"][0][index]

        if distance > max_distance:
            continue

        retrieved_items.append({
            "content": document,
            "metadata": results["metadatas"][0][index],
            "distance": distance
        })

    return retrieved_items
