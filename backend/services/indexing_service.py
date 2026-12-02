
import os
from dotenv import load_dotenv

from backend.services.github_service import fetch_repository
from backend.services.parser import parse_python_file
from backend.services.chunker import create_chunks
from backend.services.embedding_service import create_embeddings
from backend.services.vector_store import store_embeddings


load_dotenv()


def index_repository(repo_url):

    token = os.getenv("GITHUB_TOKEN")

    print("Fetching repository...")

    repository = fetch_repository(
        repo_url,
        token=token
    )

    print("Repository:", repository["name"])

    all_parsed_items = []

    print("\nParsing Python files...")

    for file in repository["files"]:

        if not file["path"].endswith(".py"):
            continue

        parsed_items = parse_python_file(
            file["path"],
            file["content"]
        )

        all_parsed_items.extend(parsed_items)

    print("Total parsed items:", len(all_parsed_items))

    print("\nCreating chunks...")

    chunks = create_chunks(
        all_parsed_items,
        repository=repository["name"]
    )

    print("Total chunks:", len(chunks))

    # Display structural metadata statistics
    print("\nChecking chunk metadata...")

    files = set()
    modules = set()
    relationship_groups = set()

    for chunk in chunks:

        metadata = chunk["metadata"]

        files.add(metadata.get("file_name"))
        modules.add(metadata.get("module_name"))
        relationship_groups.add(
            metadata.get("relationship_group")
        )

    print("Unique files:", len(files))
    print("Unique modules:", len(modules))
    print("Relationship groups:", len(relationship_groups))

    print("\nCreating embeddings...")

    embedded_chunks = create_embeddings(chunks)

    print("Total embeddings:", len(embedded_chunks))

    print("\nStoring in ChromaDB...")

    stored_count = store_embeddings(embedded_chunks)

    print("Total stored:", stored_count)

    return {
        "repository": repository["name"],
        "parsed_items": len(all_parsed_items),
        "chunks": len(chunks),
        "embeddings": len(embedded_chunks),
        "stored": stored_count,
        "unique_files": len(files),
        "unique_modules": len(modules),
        "relationship_groups": len(relationship_groups)
    }
