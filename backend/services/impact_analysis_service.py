
from collections import deque

from backend.services.code_graph_service import (
    build_codebase_graph
)


def analyze_node_impact(
    repository,
    node_id,
    max_depth=5,
    graph=None,
    verbose=True
):

    if verbose:
        print("Analyzing node impact...")

    if graph is None:
        graph = build_codebase_graph(repository)

    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])

    node_lookup = {
        node["id"]: node
        for node in nodes
    }

    if node_id not in node_lookup:

        return {
            "repository": repository,
            "target": node_id,
            "found": False,
            "message": "Node not found in repository graph.",
            "direct_impacts": [],
            "indirect_impacts": [],
            "total_impacts": 0
        }

    reverse_graph = {
        node["id"]: []
        for node in nodes
    }

    for edge in edges:

        source = edge.get("source")
        target = edge.get("target")

        if source in reverse_graph and target in reverse_graph:

            reverse_graph[target].append({
                "node_id": source,
                "relationship": edge.get("type", "unknown"),
                "label": edge.get("label", "")
            })

    visited = {node_id}

    queue = deque([
        (node_id, 0)
    ])

    direct_impacts = []
    indirect_impacts = []

    while queue:

        current_node, depth = queue.popleft()

        if depth >= max_depth:
            continue

        for dependency in reverse_graph.get(current_node, []):

            dependent_id = dependency["node_id"]

            if dependent_id in visited:
                continue

            visited.add(dependent_id)

            dependent_node = node_lookup[dependent_id]

            impact = {
                "id": dependent_id,
                "name": dependent_node.get(
                    "name",
                    dependent_node.get("label", dependent_id)
                ),
                "type": dependent_node.get("type", "unknown"),
                "file_path": dependent_node.get("file_path"),
                "relationship": dependency["relationship"],
                "relationship_label": dependency["label"],
                "depth": depth + 1
            }

            if depth == 0:
                direct_impacts.append(impact)
            else:
                indirect_impacts.append(impact)

            queue.append((
                dependent_id,
                depth + 1
            ))

    return {
        "repository": repository,
        "target": node_id,
        "found": True,
        "target_details": node_lookup[node_id],
        "direct_impacts": direct_impacts,
        "indirect_impacts": indirect_impacts,
        "total_impacts": (
            len(direct_impacts) +
            len(indirect_impacts)
        ),
        "max_depth": max_depth
    }
