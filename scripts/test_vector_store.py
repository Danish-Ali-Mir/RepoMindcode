
from backend.services.embedding_service import create_embeddings
from backend.services.vector_store import store_embeddings, search_code


test_chunks = [
    {
        "content": "def add(a, b):\n    return a + b",
        "metadata": {
            "repository": "RepoMindcode",
            "type": "function",
            "name": "add",
            "file_path": "calculator.py",
            "language": "python"
        }
    },
    {
        "content": "def multiply(a, b):\n    return a * b",
        "metadata": {
            "repository": "RepoMindcode",
            "type": "function",
            "name": "multiply",
            "file_path": "calculator.py",
            "language": "python"
        }
    }
]


print("Creating embeddings...")

embedded_chunks = create_embeddings(test_chunks)

print("Storing embeddings in ChromaDB...")

stored_count = store_embeddings(embedded_chunks)

print("Total stored:", stored_count)


print("\nSearching for relevant code...")

query = "Which function multiplies two numbers?"

query_embedding = create_embeddings([
    {
        "content": query,
        "metadata": {
            "repository": "RepoMindcode",
            "type": "query",
            "name": "search_query",
            "file_path": "query",
            "language": "python"
        }
    }
])[0]["embedding"]

results = search_code(query_embedding, n_results=2)


for index, document in enumerate(results["documents"][0], start=1):

    print(f"\nResult {index}")
    print("Code:", document)
    print("Metadata:", results["metadatas"][0][index - 1])
