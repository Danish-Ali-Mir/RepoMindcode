
from backend.services.retrieval_service import retrieve_relevant_code

question = "Explain how the crop prediction model is trained and how predictions are generated."

repository = "Danish-Ali-Mir/Machine-Learning-Projects"

print("\nRepoMindcode Multi-File Retrieval")
print("=" * 60)

results = retrieve_relevant_code(
    query=question,
    n_results=5,
    max_distance=1.50,
    repository=repository
)

if not results:
    print("No relevant code found.")

else:
    for index, item in enumerate(results, start=1):
        metadata = item["metadata"]

        print(f"\nResult {index}")
        print("-" * 40)
        print("File:", metadata.get("file_path"))
        print("Name:", metadata.get("name"))
        print("Type:", metadata.get("type"))
        print("Distance:", round(item["distance"], 4))
        print("Relevance score:", round(item["relevance_score"], 4))
        print("\nCode:")
        print(item["content"][:500])

print("\nTest completed!")
