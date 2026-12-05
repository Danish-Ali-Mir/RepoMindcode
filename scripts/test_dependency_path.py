
from backend.services.graph_visualization_service import (
    generate_visualization_data
)

from backend.services.dependency_path_service import (
    find_dependency_path
)


REPOSITORY = "Danish-Ali-Mir/Machine-Learning-Projects"

print("Testing Dependency Path Analysis")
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
    print("Available nodes:")

    for node in graph["nodes"]:
        print(node.get("id"), node.get("type"))

else:

    result = find_dependency_path(
        repository=REPOSITORY,
        source_id=source_node["id"],
        target_id=target_node["id"],
        graph=graph
    )

    print("\nDEPENDENCY PATH RESULT")
    print("-" * 60)

    print("Found:", result["found"])
    print("Message:", result["message"])
    print("Total nodes:", result["total_nodes"])
    print("Total edges:", result["total_edges"])

    if result["found"]:

        print("\nPATH:")

        for index, node in enumerate(result["path"]):

            print(
                f'{index + 1}. {node["name"]} '
                f'({node["type"]})'
            )

        print("\nRELATIONSHIPS:")

        for edge in result["relationships"]:

            print(
                f'{edge["source"]} '
                f'-- {edge["relationship"]} --> '
                f'{edge["target"]}'
            )

print("\nDependency path test completed!")
