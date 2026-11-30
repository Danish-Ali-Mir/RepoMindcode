
from backend.services.embedding_service import create_embeddings
from backend.services.vector_store import search_code


query = "How does the crop prediction system work?"

repository = "Danish-Ali-Mir/Machine-Learning-Projects"

query_chunk = [{
    "content": query,
    "metadata": {
        "repository": "query",
        "type": "query",
        "name": "search_query",
        "file_path": "query",
        "language": "python"
    }
}]

print("Creating query embedding...")
embedded_query = create_embeddings(query_chunk)

query_embedding = embedded_query[0]["embedding"]

print("\nSearching repository:", repository)

results = search_code(
    query_embedding,
    n_results=5,
    repository=repository
)

documents = results["documents"][0]
metadatas = results["metadatas"][0]
distances = results["distances"][0]

if not documents:
    print("\nNo results found for this repository.")
else:
    for i, document in enumerate(documents):
        print(f"\nResult {i + 1}")
        print("Repository:", metadatas[i].get("repository"))
        print("File:", metadatas[i].get("file_path"))
        print("Name:", metadatas[i].get("name"))
        print("Distance:", distances[i])
        print("Code preview:", document[:300])
