
import chromadb


client = chromadb.PersistentClient(path="storage/chroma")

collection = client.get_or_create_collection(
    name="repomind_code"
)


def store_embeddings(embedded_chunks):

    if not embedded_chunks:
        return 0

    # Identify repositories being updated
    repositories = {
        chunk["metadata"].get("repository")
        for chunk in embedded_chunks
        if chunk["metadata"].get("repository")
    }

    # Remove old records only for these repositories
    for repository in repositories:
        collection.delete(
            where={"repository": repository}
        )

    ids = []
    documents = []
    metadatas = []
    embeddings = []

    # Prepare fresh records
    for index, chunk in enumerate(embedded_chunks):

        metadata = chunk["metadata"]

        chunk_id = (
            f"{metadata['repository']}_"
            f"{metadata['file_path']}_"
            f"{metadata['name']}_"
            f"{index}"
        )

        ids.append(chunk_id)
        documents.append(chunk["content"])
        metadatas.append(metadata)
        embeddings.append(chunk["embedding"])

    # Store the latest repository data
    collection.add(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings
    )

    return len(ids)


def search_code(query_embedding, n_results=3, repository=None):

    search_options = {
        "query_embeddings": [query_embedding],
        "n_results": n_results,
        "include": [
            "documents",
            "metadatas",
            "distances"
        ]
    }

    if repository:
        search_options["where"] = {
            "repository": repository
        }

    results = collection.query(**search_options)

    return results
