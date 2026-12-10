
from backend.services.architecture_recommendation_service import (
    generate_architecture_recommendations
)


REPOSITORY = "Danish-Ali-Mir/Machine-Learning-Projects"


def main():

    print("=" * 60)
    print("TESTING ARCHITECTURE RECOMMENDATIONS")
    print("=" * 60)

    result = generate_architecture_recommendations(
        repository=REPOSITORY
    )

    print("\nTOTAL RECOMMENDATIONS")
    print("-" * 60)

    print(result["total_recommendations"])

    for index, recommendation in enumerate(
        result["recommendations"],
        start=1
    ):

        print(f"\nRECOMMENDATION {index}")
        print("Title:", recommendation["title"])
        print("Severity:", recommendation["severity"])
        print("Problem:", recommendation["problem"])
        print("Recommendation:", recommendation["recommendation"])
        print("Expected Benefit:", recommendation["expected_benefit"])

    assert "recommendations" in result
    assert isinstance(result["recommendations"], list)
    assert result["total_recommendations"] == len(
        result["recommendations"]
    )

    print("\nARCHITECTURE RECOMMENDATION TEST PASSED!")


if __name__ == "__main__":
    main()
