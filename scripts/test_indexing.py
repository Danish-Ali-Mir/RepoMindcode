
from backend.services.indexing_service import index_repository


repo_url = "https://github.com/Danish-Ali-Mir/Machine-Learning-Projects"

print("Starting RepoMindcode indexing...\n")

result = index_repository(repo_url)

print("\nIndexing Summary")
print("-" * 40)

print("Repository:", result["repository"])
print("Parsed items:", result["parsed_items"])
print("Total chunks:", result["chunks"])
print("Stored in ChromaDB:", result["stored"])

print("\nRepository indexing completed!")
