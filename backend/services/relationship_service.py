
import ast
import builtins
import json

from backend.services.vector_store import get_repository_chunks


def extract_imports(chunks):

    external_modules = set()
    external_symbols = set()

    for chunk in chunks:

        metadata = chunk["metadata"]

        if metadata.get("type") != "import":
            continue

        code = chunk["content"]

        try:
            tree = ast.parse(code)
        except SyntaxError:
            continue

        for node in ast.walk(tree):

            if isinstance(node, ast.Import):

                for alias in node.names:

                    external_modules.add(
                        alias.asname or alias.name.split(".")[0]
                    )

            elif isinstance(node, ast.ImportFrom):

                if node.module:
                    external_modules.add(
                        node.module.split(".")[0]
                    )

                for alias in node.names:

                    external_symbols.add(
                        alias.asname or alias.name
                    )

    return external_modules, external_symbols


def build_relationship_graph(repository):

    print("Building code relationship graph...")

    chunks = get_repository_chunks(repository)

    nodes = {}
    symbols = {}

    # Identify imported libraries and symbols
    external_modules, external_symbols = extract_imports(chunks)

    # First pass: identify code structures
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

    internal_edges = []
    external_calls = []
    builtin_calls = []
    unresolved_calls = []

    seen_edges = set()
    seen_calls = set()

    # Second pass: classify detected calls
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

            target_name = call.split(".")[-1]
            root_name = call.split(".")[0]

            # Internal repository relationship
            matching_targets = symbols.get(target_name, [])

            if matching_targets:

                for target_id in matching_targets:

                    edge_key = (caller_id, target_id, call)

                    if edge_key not in seen_edges:

                        internal_edges.append({
                            "source": caller_id,
                            "target": target_id,
                            "call": call
                        })

                        seen_edges.add(edge_key)

                continue

            call_key = (caller_id, call)

            if call_key in seen_calls:
                continue

            seen_calls.add(call_key)

            # Python built-in function
            if (
                target_name in dir(builtins)
                and hasattr(builtins, target_name)
                and callable(getattr(builtins, target_name))
            ):

                builtin_calls.append({
                    "source": caller_id,
                    "call": call
                })

            # External library call
            elif (
                root_name in external_modules
                or root_name in external_symbols
                or target_name in external_symbols
            ):

                external_calls.append({
                    "source": caller_id,
                    "call": call
                })

            # Unknown or unresolved call
            else:

                unresolved_calls.append({
                    "source": caller_id,
                    "call": call,
                    "file_path": file_path
                })

    return {
        "repository": repository,
        "nodes": list(nodes.values()),
        "edges": internal_edges,
        "external_calls": external_calls,
        "builtin_calls": builtin_calls,
        "unresolved_calls": unresolved_calls
    }
