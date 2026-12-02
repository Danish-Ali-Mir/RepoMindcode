
from backend.services.embedding_service import create_embeddings
from backend.services.vector_store import search_code


# Small ranking adjustments for useful code structures
TYPE_PRIORITY = {
    "function": 0.20,
    "class": 0.15,
    "module": 0.10,
    "import": 0.0
}


def retrieve_relevant_code(
    query,
    n_results=5,
    max_distance=1.50,
    repository=None
):

    # Convert the question into an embedding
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

    # Retrieve a larger candidate pool
    candidate_count = max(n_results * 5, 15)

    results = search_code(
        query_embedding,
        n_results=candidate_count,
        repository=repository
    )

    if not results["documents"] or not results["documents"][0]:
        return []

    candidates = []

    for index, document in enumerate(results["documents"][0]):

        distance = results["distances"][0][index]
        metadata = results["metadatas"][0][index]

        if distance > max_distance:
            continue

        code_type = metadata.get("type", "unknown")
        priority = TYPE_PRIORITY.get(code_type, 0.0)

        relevance_score = distance - priority

        candidates.append({
            "content": document,
            "metadata": metadata,
            "distance": distance,
            "relevance_score": relevance_score
        })

    # Sort by relevance
    candidates.sort(
        key=lambda item: item["relevance_score"]
    )

    # Select diverse results
    selected_items = []
    seen_structures = set()

    for item in candidates:

        metadata = item["metadata"]

        file_path = metadata.get("file_path", "unknown")
        name = metadata.get("name", "unknown")
        code_type = metadata.get("type", "unknown")

        # Avoid retrieving the same structure repeatedly
        structure_key = (
            file_path,
            name,
            code_type
        )

        if structure_key in seen_structures:
            continue

        selected_items.append(item)
        seen_structures.add(structure_key)

        if len(selected_items) >= n_results:
            break

    return selected_items
