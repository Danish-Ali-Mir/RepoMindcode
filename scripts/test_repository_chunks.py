
import json

from backend.services.vector_store import get_repository_chunks


REPOSITORY = "Danish-Ali-Mir/Machine-Learning-Projects"


print("Testing repository chunk retrieval...")
print("=" * 50)

chunks = get_repository_chunks(REPOSITORY)

print("Total retrieved chunks:", len(chunks))

total_calls = 0

for index, chunk in enumerate(chunks, start=1):

    metadata = chunk["metadata"]

    calls = json.loads(
        metadata.get("calls", "[]")
    )

    total_calls += len(calls)

    print(f"\nChunk {index}")
    print("File:", metadata.get("file_path"))
    print("Name:", metadata.get("name"))
    print("Type:", metadata.get("type"))
    print("Calls:", calls)

print("\n" + "=" * 50)
print("Total chunks:", len(chunks))
print("Total detected calls:", total_calls)

print("\nTest completed!")
