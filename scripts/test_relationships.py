
from backend.services.relationship_service import (
    build_relationship_graph
)


REPOSITORY = "Danish-Ali-Mir/Machine-Learning-Projects"


print("Testing RepoMindcode Relationship Analyzer")
print("=" * 55)

graph = build_relationship_graph(REPOSITORY)

nodes = graph["nodes"]
edges = graph["edges"]
unresolved = graph["unresolved_calls"]

print("\nRepository:", graph["repository"])

print("\nTotal nodes:", len(nodes))
print("Total relationships:", len(edges))
print("Unresolved calls:", len(unresolved))


print("\nDISCOVERED CODE STRUCTURES")
print("-" * 55)

for node in nodes:

    print(
        f'{node["type"]}: {node["name"]} '
        f'| File: {node["file_path"]}'
    )


print("\nDISCOVERED RELATIONSHIPS")
print("-" * 55)

for edge in edges:

    print(
        f'{edge["source"]} '
        f'-- calls [{edge["call"]}] --> '
        f'{edge["target"]}'
    )


print("\nUNRESOLVED CALLS")
print("-" * 55)

for item in unresolved:

    print(
        f'{item["source"]} '
        f'-- calls --> {item["call"]}'
    )


print("\nRelationship analysis completed!")
