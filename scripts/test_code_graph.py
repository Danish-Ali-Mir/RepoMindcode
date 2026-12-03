
from backend.services.code_graph_service import (
    build_codebase_graph
)


REPOSITORY = "Danish-Ali-Mir/Machine-Learning-Projects"


print("Testing RepoMindcode Unified Codebase Graph")
print("=" * 65)

graph = build_codebase_graph(REPOSITORY)


# Extract graph components
nodes = graph["nodes"]
edges = graph["edges"]

external_calls = graph["external_calls"]
builtin_calls = graph["builtin_calls"]
unresolved_calls = graph["unresolved_calls"]

artifacts = graph["artifacts"]


# Display summary
print("\nUNIFIED GRAPH SUMMARY")
print("-" * 65)

print("Repository:", graph["repository"])
print("Code structures:", len(nodes))
print("Internal relationships:", len(edges))
print("External calls:", len(external_calls))
print("Built-in calls:", len(builtin_calls))
print("Unresolved calls:", len(unresolved_calls))

print(
    "Artifact producers:",
    len(artifacts["producers"])
)

print(
    "Artifact consumers:",
    len(artifacts["consumers"])
)

print(
    "Artifact dependencies:",
    len(artifacts["dependencies"])
)


# Display artifact dependencies
print("\nARTIFACT DEPENDENCIES")
print("-" * 65)

for dependency in artifacts["dependencies"]:

    print(
        f'{dependency["producer"]} '
        f'-- produces --> {dependency["artifact"]} '
        f'-- consumed by --> {dependency["consumer"]}'
    )


# Display internal relationships
print("\nINTERNAL CODE RELATIONSHIPS")
print("-" * 65)

for edge in edges:

    print(
        f'{edge["source"]} '
        f'-- calls [{edge["call"]}] --> '
        f'{edge["target"]}'
    )


print("\nUnified graph analysis completed!")
