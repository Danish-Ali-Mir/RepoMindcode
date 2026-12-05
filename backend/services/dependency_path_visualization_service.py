
from backend.services.dependency_path_service import (
    find_all_dependency_paths
)


def generate_dependency_path_visualization(
    repository,
    source_id,
    target_id,
    graph=None,
    max_depth=10,
    max_paths=20,
    verbose=True
):

    if verbose:
        print("Generating dependency path visualization data...")

    result = find_all_dependency_paths(
        repository=repository,
        source_id=source_id,
        target_id=target_id,
        graph=graph,
        max_depth=max_depth,
        max_paths=max_paths,
        verbose=False
    )

    if not result["found"]:

        return {
            "found": False,
            "repository": repository,
            "source": source_id,
            "target": target_id,
            "nodes": [],
            "edges": [],
            "total_nodes": 0,
            "total_edges": 0,
            "total_paths": 0,
            "message": result["message"]
        }

    highlighted_nodes = {}
    highlighted_edges = []

    for path_index, path_data in enumerate(
        result["paths"],
        start=1
    ):

        for node in path_data["path"]:

            node_id = node["id"]

            if node_id not in highlighted_nodes:

                highlighted_nodes[node_id] = {
                    **node,
                    "path_numbers": []
                }

            highlighted_nodes[node_id]["path_numbers"].append(
                path_index
            )

        for edge in path_data["relationships"]:

            edge_id = (
                f'{edge["source"]}::'
                f'{edge["relationship"]}::'
                f'{edge["target"]}'
            )

            existing_edge = next(
                (
                    item for item in highlighted_edges
                    if item["id"] == edge_id
                ),
                None
            )

            if existing_edge is None:

                highlighted_edges.append({
                    "id": edge_id,
                    **edge,
                    "path_numbers": [path_index]
                })

            else:

                existing_edge["path_numbers"].append(
                    path_index
                )

    return {
        "found": True,
        "repository": repository,
        "source": source_id,
        "target": target_id,
        "nodes": list(highlighted_nodes.values()),
        "edges": highlighted_edges,
        "total_nodes": len(highlighted_nodes),
        "total_edges": len(highlighted_edges),
        "total_paths": result["total_paths"],
        "paths": result["paths"],
        "message": "Dependency path visualization data generated."
    }
