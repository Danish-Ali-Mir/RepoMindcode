
from collections import deque

from backend.services.code_graph_service import (
    build_codebase_graph
)


def find_dependency_path(
    repository,
    source_id,
    target_id,
    graph=None,
    max_depth=10,
    verbose=True
):

    if verbose:
        print("Finding dependency path...")

    if graph is None:
        graph = build_codebase_graph(repository)

    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])

    node_lookup = {
        node["id"]: node
        for node in nodes
    }

    if source_id not in node_lookup:
        return {
            "found": False,
            "message": "Source node not found.",
            "path": [],
            "total_nodes": 0,
            "total_edges": 0
        }

    if target_id not in node_lookup:
        return {
            "found": False,
            "message": "Target node not found.",
            "path": [],
            "total_nodes": 0,
            "total_edges": 0
        }

    adjacency = {
        node["id"]: []
        for node in nodes
    }

    for edge in edges:

        source = edge.get("source")
        target = edge.get("target")

        if source in adjacency and target in adjacency:

            adjacency[source].append({
                "node_id": target,
                "relationship": edge.get("type", "unknown"),
                "label": edge.get("label", "")
            })

    queue = deque([
        (source_id, [source_id], [])
    ])

    visited = {source_id}

    while queue:

        current_node, current_path, path_edges = queue.popleft()

        if current_node == target_id:

            path_details = []

            for node_id in current_path:

                node = node_lookup[node_id]

                path_details.append({
                    "id": node_id,
                    "name": node.get(
                        "name",
                        node.get("label", node_id)
                    ),
                    "type": node.get("type", "unknown"),
                    "file_path": node.get("file_path")
                })

            return {
                "found": True,
                "repository": repository,
                "source": source_id,
                "target": target_id,
                "path": path_details,
                "relationships": path_edges,
                "total_nodes": len(path_details),
                "total_edges": len(path_edges),
                "message": "Dependency path found."
            }

        if len(path_edges) >= max_depth:
            continue

        for dependency in adjacency.get(current_node, []):

            next_node = dependency["node_id"]

            if next_node in visited:
                continue

            visited.add(next_node)

            next_edge = {
                "source": current_node,
                "target": next_node,
                "relationship": dependency["relationship"],
                "label": dependency["label"]
            }

            queue.append((
                next_node,
                current_path + [next_node],
                path_edges + [next_edge]
            ))

    return {
        "found": False,
        "repository": repository,
        "source": source_id,
        "target": target_id,
        "path": [],
        "relationships": [],
        "total_nodes": 0,
        "total_edges": 0,
        "message": "No dependency path found."
    }


def find_all_dependency_paths(
    repository,
    source_id,
    target_id,
    graph=None,
    max_depth=10,
    max_paths=20,
    verbose=True
):

    if verbose:
        print("Finding all dependency paths...")

    if graph is None:
        graph = build_codebase_graph(repository)

    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])

    node_lookup = {
        node["id"]: node
        for node in nodes
    }

    if source_id not in node_lookup:
        return {
            "found": False,
            "message": "Source node not found.",
            "paths": [],
            "total_paths": 0
        }

    if target_id not in node_lookup:
        return {
            "found": False,
            "message": "Target node not found.",
            "paths": [],
            "total_paths": 0
        }

    if max_depth < 0 or max_paths <= 0:
        return {
            "found": False,
            "repository": repository,
            "source": source_id,
            "target": target_id,
            "paths": [],
            "total_paths": 0,
            "max_depth": max_depth,
            "max_paths": max_paths,
            "message": "Invalid search limits."
        }

    adjacency = {
        node["id"]: []
        for node in nodes
    }

    for edge in edges:

        source = edge.get("source")
        target = edge.get("target")

        if source in adjacency and target in adjacency:

            adjacency[source].append({
                "node_id": target,
                "relationship": edge.get("type", "unknown"),
                "label": edge.get("label", "")
            })

    queue = deque([
        (source_id, [source_id], [])
    ])

    all_paths = []

    while queue and len(all_paths) < max_paths:

        current_node, current_path, path_edges = queue.popleft()

        if current_node == target_id:

            path_details = []

            for node_id in current_path:

                node = node_lookup[node_id]

                path_details.append({
                    "id": node_id,
                    "name": node.get(
                        "name",
                        node.get("label", node_id)
                    ),
                    "type": node.get("type", "unknown"),
                    "file_path": node.get("file_path")
                })

            all_paths.append({
                "path": path_details,
                "relationships": path_edges,
                "total_nodes": len(path_details),
                "total_edges": len(path_edges)
            })

            continue

        if len(path_edges) >= max_depth:
            continue

        for dependency in adjacency.get(current_node, []):

            next_node = dependency["node_id"]

            if next_node in current_path:
                continue

            next_edge = {
                "source": current_node,
                "target": next_node,
                "relationship": dependency["relationship"],
                "label": dependency["label"]
            }

            queue.append((
                next_node,
                current_path + [next_node],
                path_edges + [next_edge]
            ))

    return {
        "found": len(all_paths) > 0,
        "repository": repository,
        "source": source_id,
        "target": target_id,
        "paths": all_paths,
        "total_paths": len(all_paths),
        "max_depth": max_depth,
        "max_paths": max_paths,
        "message": (
            "Dependency paths found."
            if all_paths
            else "No dependency paths found."
        )
    }
