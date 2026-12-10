
from backend.services.graph_analytics_service import (
    analyze_graph_analytics
)


REPOSITORY = "Danish-Ali-Mir/Machine-Learning-Projects"


def test_graph_analytics():

    print("\nTesting RepoMindcode Advanced Graph Analytics")
    print("=" * 60)

    analytics = analyze_graph_analytics(
        repository=REPOSITORY,
        verbose=True
    )

    print("\nCONNECTED COMPONENTS")
    print("-" * 60)

    for index, component in enumerate(
        analytics["connected_components"],
        start=1
    ):
        print(f"\nComponent {index}")

        for node_id in component:
            print(f"  {node_id}")

    print("\nISOLATED COMPONENTS")
    print("-" * 60)

    for component in analytics["isolated_components"]:
        print(
            f"{component['name']} | "
            f"Type: {component['type']}"
        )

    print("\nADVANCED GRAPH ANALYTICS TEST PASSED!")


if __name__ == "__main__":
    test_graph_analytics()
