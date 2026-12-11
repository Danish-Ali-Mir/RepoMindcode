
from backend.services.code_graph_service import (
    build_codebase_graph
)


def generate_visualization_data(repository):

    print("Generating graph visualization data...")

    graph = build_codebase_graph(repository)

    nodes = []
    edges = []

    seen_nodes = set()

    for item in graph["nodes"]:

        node_id = item["id"]

        if node_id in seen_nodes:
            continue

        nodes.append({
            "id": node_id,
            "label": item["name"],
            "type": item["type"],
            "file_path": item["file_path"]
        })

        seen_nodes.add(node_id)

    for edge in graph["edges"]:

        edges.append({
            "source": edge["source"],
            "target": edge["target"],
            "label": edge["call"],
            "type": "function_call"
        })

    for dependency in graph["artifacts"]["dependencies"]:

        artifact_id = (
            f'artifact::{dependency["artifact"]}'
        )

        producer_id = next(
            (
                node["id"]
                for node in graph["nodes"]
                if node["file_path"] == dependency["producer"]
                and node["type"] == "module"
            ),
            None
        )

        consumer_id = next(
            (
                node["id"]
                for node in graph["nodes"]
                if node["file_path"] == dependency["consumer"]
                and node["type"] == "module"
            ),
            None
        )

        if artifact_id not in seen_nodes:

            nodes.append({
                "id": artifact_id,
                "label": dependency["artifact"],
                "type": "artifact",
                "file_path": dependency["producer"],
                "producer_file": dependency["producer"],
                "consumer_file": dependency["consumer"]
            })

            seen_nodes.add(artifact_id)

        if producer_id:

            edges.append({
                "source": producer_id,
                "target": artifact_id,
                "label": "produces",
                "type": "artifact_dependency"
            })

        if consumer_id:

            edges.append({
                "source": artifact_id,
                "target": consumer_id,
                "label": "consumes",
                "type": "artifact_dependency"
            })

    return {
        "repository": repository,
        "nodes": nodes,
        "edges": edges,
        "statistics": {
            "total_nodes": len(nodes),
            "total_edges": len(edges)
        }
    }
