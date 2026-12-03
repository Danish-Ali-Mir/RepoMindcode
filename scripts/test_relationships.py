
from backend.services.relationship_service import (
    build_relationship_graph
)


REPOSITORY = "Danish-Ali-Mir/Machine-Learning-Projects"


print("Testing RepoMindcode Relationship Analyzer")
print("=" * 60)

graph = build_relationship_graph(REPOSITORY)

nodes = graph["nodes"]
edges = graph["edges"]
external = graph["external_calls"]
builtins = graph["builtin_calls"]
unresolved = graph["unresolved_calls"]


# Display summary
print("\nRELATIONSHIP SUMMARY")
print("-" * 60)

print("Repository:", graph["repository"])
print("Total code structures:", len(nodes))
print("Internal relationships:", len(edges))
print("External calls:", len(external))
print("Python built-in calls:", len(builtins))
print("Unresolved calls:", len(unresolved))


# Display code structures
print("\nCODE STRUCTURES")
print("-" * 60)

for node in nodes:

    print(
        f'{node["type"]}: {node["name"]} '
        f'| File: {node["file_path"]}'
    )


# Display internal relationships
print("\nINTERNAL RELATIONSHIPS")
print("-" * 60)

for edge in edges:

    print(
        f'{edge["source"]} '
        f'-- calls [{edge["call"]}] --> '
        f'{edge["target"]}'
    )


# Display external calls
print("\nEXTERNAL LIBRARY CALLS")
print("-" * 60)

for item in external:

    print(
        f'{item["source"]} '
        f'-- calls --> {item["call"]}'
    )


# Display built-in calls
print("\nPYTHON BUILT-IN CALLS")
print("-" * 60)

for item in builtins:

    print(
        f'{item["source"]} '
        f'-- calls --> {item["call"]}'
    )


# Display unresolved calls
print("\nUNRESOLVED CALLS")
print("-" * 60)

for item in unresolved:

    print(
        f'{item["source"]} '
        f'-- calls --> {item["call"]}'
    )


print("\nRelationship analysis completed!")
