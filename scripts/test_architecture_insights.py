
from backend.services.architecture_insights_service import (
    generate_architecture_insights
)


REPOSITORY = "Danish-Ali-Mir/Machine-Learning-Projects"


def test_architecture_insights():

    print("\nTesting RepoMindcode Architecture Insights")
    print("=" * 60)

    result = generate_architecture_insights(
        repository=REPOSITORY
    )

    print("\nINSIGHTS SUMMARY")
    print("-" * 60)

    print(f"Repository: {result['repository']}")
    print(f"Total insights: {result['total_insights']}")

    for index, insight in enumerate(
        result["insights"],
        start=1
    ):
        print(f"\nInsight {index}")
        print(f"Title: {insight['title']}")
        print(f"Category: {insight['category']}")
        print(f"Severity: {insight['severity']}")
        print(f"Description: {insight['description']}")

        if "node_id" in insight:
            print(f"Related node: {insight['node_id']}")

    print("\nARCHITECTURE INSIGHTS TEST COMPLETED!")


if __name__ == "__main__":
    test_architecture_insights()
