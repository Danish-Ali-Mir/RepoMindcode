
from backend.services.graph_visualization_service import (
    generate_visualization_data
)


REPOSITORY = "Danish-Ali-Mir/Machine-Learning-Projects"


print("Testing RepoMindcode Graph Visualization Data")
print("=" * 65)

graph_data = generate_visualization_data(REPOSITORY)


print("\nGRAPH STATISTICS")
print("-" * 65)

print("Repository:", graph_data["repository"])
print("Total nodes:", graph_data["statistics"]["total_nodes"])
print("Total edges:", graph_data["statistics"]["total_edges"])


print("\nGRAPH NODES")
print("-" * 65)

for node in graph_data["nodes"]:

    print(
        f'ID: {node["id"]} '
        f'| Label: {node["label"]} '
        f'| Type: {node["type"]}'
    )


print("\nGRAPH EDGES")
print("-" * 65)

for edge in graph_data["edges"]:

    print(
        f'{edge["source"]} '
        f'-- {edge["label"]} --> '
        f'{edge["target"]} '
        f'| Type: {edge["type"]}'
    )


print("\nGraph visualization data generated successfully!")
