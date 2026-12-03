
from backend.services.relationship_service import (
    build_relationship_graph
)

from backend.services.artifact_service import (
    build_artifact_graph
)


def build_codebase_graph(repository):

    print("Building unified codebase knowledge graph...")

    # Analyze code relationships
    relationship_graph = build_relationship_graph(
        repository
    )

    # Analyze artifact dependencies
    artifact_graph = build_artifact_graph(
        repository
    )

    # Combine both graphs
    unified_graph = {
        "repository": repository,

        "nodes": relationship_graph["nodes"],

        "edges": relationship_graph["edges"],

        "external_calls": relationship_graph[
            "external_calls"
        ],

        "builtin_calls": relationship_graph[
            "builtin_calls"
        ],

        "unresolved_calls": relationship_graph[
            "unresolved_calls"
        ],

        "artifacts": {
            "producers": artifact_graph["producers"],
            "consumers": artifact_graph["consumers"],
            "dependencies": artifact_graph["edges"]
        }
    }

    return unified_graph
