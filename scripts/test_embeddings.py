
from backend.services.embedding_service import create_embeddings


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

results = create_embeddings(test_chunks)

print("\nEmbedding Results")
print("-" * 40)

print("Total embedded chunks:", len(results))

for index, result in enumerate(results, start=1):

    print(f"\nChunk {index}")
    print("Function:", result["metadata"]["name"])
    print("File:", result["metadata"]["file_path"])
    print("Vector dimensions:", len(result["embedding"]))
    print("First five values:", result["embedding"][:5])

print("\nEmbedding test completed!")
