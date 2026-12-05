
from backend.services.graph_visualization_service import (
    generate_visualization_data
)

from backend.services.dependency_path_service import (
    find_all_dependency_paths
)


REPOSITORY = "Danish-Ali-Mir/Machine-Learning-Projects"

print("Testing All Dependency Paths")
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

    result = find_all_dependency_paths(
        repository=REPOSITORY,
        source_id=source_node["id"],
        target_id=target_node["id"],
        graph=graph,
        max_depth=10,
        max_paths=20
    )

    print("\nALL DEPENDENCY PATHS")
    print("-" * 60)

    print("Found:", result["found"])
    print("Total paths:", result["total_paths"])
    print("Message:", result["message"])

    for index, path_data in enumerate(
        result["paths"],
        start=1
    ):

        print(f"\nPATH {index}")

        for node_index, node in enumerate(
            path_data["path"],
            start=1
        ):

            print(
                f'{node_index}. {node["name"]} '
                f'({node["type"]})'
            )

        print("Relationships:")

        for edge in path_data["relationships"]:

            print(
                f'{edge["source"]} '
                f'-- {edge["relationship"]} --> '
                f'{edge["target"]}'
            )

print("\nAll dependency paths test completed!")
