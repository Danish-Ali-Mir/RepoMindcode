
from backend.services.impact_analysis_service import (
    analyze_node_impact
)


REPOSITORY = "Danish-Ali-Mir/Machine-Learning-Projects"

TARGET_NODE = (
    "crops predictions model/main.py::function::predict"
)


print("Testing RepoMindcode Node Impact Analysis")
print("=" * 60)

result = analyze_node_impact(
    REPOSITORY,
    TARGET_NODE
)

print("\nIMPACT ANALYSIS SUMMARY")
print("-" * 60)

print("Target:", result["target"])
print("Found:", result["found"])

if result["found"]:

    print(
        "\nDirect Impacts:",
        len(result["direct_impacts"])
    )

    for impact in result["direct_impacts"]:
        print(
            f'- {impact["name"]} '
            f'({impact["type"]})'
        )

    print(
        "\nIndirect Impacts:",
        len(result["indirect_impacts"])
    )

    for impact in result["indirect_impacts"]:
        print(
            f'- {impact["name"]} '
            f'({impact["type"]}) '
            f'[Depth: {impact["depth"]}]'
        )

    print(
        "\nTotal Impacts:",
        result["total_impacts"]
    )

else:

    print(result["message"])

print("\nImpact analysis test completed!")
