
import json

from backend.services.vector_store import get_repository_chunks


def build_relationship_graph(repository):

    print("Building code relationship graph...")

    chunks = get_repository_chunks(repository)

    # Store unique code structures
    nodes = {}
    symbols = {}

    # First pass: identify functions, classes and modules
    for chunk in chunks:

        metadata = chunk["metadata"]

        name = metadata.get("name", "unknown")
        code_type = metadata.get("type", "unknown")
        file_path = metadata.get("file_path", "unknown")

        if code_type not in ["function", "class", "module"]:
            continue

        node_id = f"{file_path}::{code_type}::{name}"

        if node_id not in nodes:

            nodes[node_id] = {
                "id": node_id,
                "name": name,
                "type": code_type,
                "file_path": file_path
            }

            symbols.setdefault(name, []).append(node_id)

    edges = []
    unresolved_calls = []

    # Second pass: identify relationships
    for chunk in chunks:

        metadata = chunk["metadata"]

        caller_name = metadata.get("name", "unknown")
        caller_type = metadata.get("type", "unknown")
        file_path = metadata.get("file_path", "unknown")

        caller_id = (
            f"{file_path}::{caller_type}::{caller_name}"
        )

        if caller_id not in nodes:
            continue

        calls = json.loads(
            metadata.get("calls", "[]")
        )

        for call in calls:

            # Get the final name from calls such as model.predict()
            target_name = call.split(".")[-1]

            matching_targets = symbols.get(target_name, [])

            if matching_targets:

                for target_id in matching_targets:

                    edges.append({
                        "source": caller_id,
                        "target": target_id,
                        "call": call
                    })

            else:

                unresolved_calls.append({
                    "source": caller_id,
                    "call": call,
                    "file_path": file_path
                })

    return {
        "repository": repository,
        "nodes": list(nodes.values()),
        "edges": edges,
        "unresolved_calls": unresolved_calls
    }
