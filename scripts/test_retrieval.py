
from backend.services.retrieval_service import retrieve_relevant_code


query = "Which function multiplies two numbers?"

print("Searching for:", query)

results = retrieve_relevant_code(
    query,
    n_results=5,
    max_distance=1.10
)

print("\nFiltered Retrieval Results")
print("-" * 50)

if not results:
    print("No sufficiently relevant code found.")

for index, item in enumerate(results, start=1):

    print(f"\nResult {index}")

    print("Function:", item["metadata"]["name"])
    print("File:", item["metadata"]["file_path"])
    print("Distance:", round(item["distance"], 4))

    print("\nCode:")
    print(item["content"])

    print("-" * 50)
