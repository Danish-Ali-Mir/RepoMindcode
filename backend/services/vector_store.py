
import chromadb


client = chromadb.PersistentClient(
    path="storage/chroma"
)


collection = client.get_or_create_collection(
    name="repomind_code"
)


def store_embeddings(embedded_chunks):

    if not embedded_chunks:
        return 0

    ids = []
    documents = []
    metadatas = []
    embeddings = []

    for index, chunk in enumerate(embedded_chunks):

        ids.append(
            f"{chunk['metadata']['repository']}_{chunk['metadata']['file_path']}_{chunk['metadata']['name']}_{index}"
        )

        documents.append(chunk["content"])
        metadatas.append(chunk["metadata"])
        embeddings.append(chunk["embedding"])

    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings
    )

    return len(ids)


def search_code(
    query_embedding,
    n_results=3,
    repository=None
):

    search_options = {
        "query_embeddings": [query_embedding],
        "n_results": n_results,
        "include": [
            "documents",
            "metadatas",
            "distances"
        ]
    }

    # Restrict search to a specific repository
    if repository:
        search_options["where"] = {
            "repository": repository
        }

    results = collection.query(**search_options)

    return results
