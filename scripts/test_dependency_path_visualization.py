
from backend.services.graph_visualization_service import (
    generate_visualization_data
)

from backend.services.dependency_path_visualization_service import (
    generate_dependency_path_visualization
)


REPOSITORY = "Danish-Ali-Mir/Machine-Learning-Projects"

print("Testing Dependency Path Visualization")
print("=" * 60)

graph = generate_visualization_data(REPOSITORY)

source_node = next(
    (
        node for node in graph["nodes"]
        if node.get("type") == "module"
        and node.get("file_path", "").endswith("train_model.py")
    ),
    None
)

target_node = next(
    (
        node for node in graph["nodes"]
        if node.get("type") == "module"
        and node.get("file_path", "").endswith("main.py")
    ),
    None
)

if not source_node or not target_node:

    print("Source or target module not found.")

else:

    result = generate_dependency_path_visualization(
        repository=REPOSITORY,
        source_id=source_node["id"],
        target_id=target_node["id"],
        graph=graph
    )

    print("\nVISUALIZATION SUMMARY")
    print("-" * 60)

    print("Found:", result["found"])
    print("Message:", result["message"])
    print("Total paths:", result["total_paths"])
    print("Highlighted nodes:", result["total_nodes"])
    print("Highlighted edges:", result["total_edges"])

    print("\nHIGHLIGHTED NODES")

    for node in result["nodes"]:

        print(
            node["name"],
            "|",
            node["type"],
            "| Paths:",
            node["path_numbers"]
        )

    print("\nHIGHLIGHTED EDGES")

    for edge in result["edges"]:

        print(
            edge["source"],
            "--",
            edge["relationship"],
            "-->",
            edge["target"]
        )

        print("Path numbers:", edge["path_numbers"])

print("\nDependency path visualization test completed!")
