
from backend.services.architecture_recommendation_service import (
    generate_architecture_recommendations
)


REPOSITORY = "Danish-Ali-Mir/Machine-Learning-Projects"


def test_architecture_recommendations():

    print("=" * 60)
    print("TESTING ARCHITECTURE RECOMMENDATIONS")
    print("=" * 60)

    result = generate_architecture_recommendations(
        repository=REPOSITORY
    )

    recommendations = result.get(
        "recommendations",
        []
    )

    print("\nTOTAL RECOMMENDATIONS")
    print("-" * 60)

    print(
        result.get("total_recommendations", 0)
    )

    assert result["repository"] == REPOSITORY

    assert result["total_recommendations"] == len(
        recommendations
    )

    assert len(recommendations) > 0

    print("\nRECOMMENDATION DETAILS")
    print("-" * 60)

    for index, recommendation in enumerate(
        recommendations,
        start=1
    ):

        print(f"\nRECOMMENDATION {index}")
        print("-" * 60)

        print(
            f"Title: {recommendation['title']}"
        )

        print(
            f"Severity: {recommendation['severity']}"
        )

        print(
            f"Priority: {recommendation['priority']}"
        )

        print(
            f"Priority Score: {recommendation['priority_score']}"
        )

        print(
            f"Impact Count: {recommendation['impact_count']}"
        )

        print(
            f"Problem: {recommendation['problem']}"
        )

        print(
            f"Recommendation: {recommendation['recommendation']}"
        )

        print(
            f"Expected Benefit: {recommendation['expected_benefit']}"
        )

        print("\nAction Plan:")

        for step_number, step in enumerate(
            recommendation["action_plan"],
            start=1
        ):

            print(
                f"  {step_number}. {step}"
            )

        assert "priority" in recommendation
        assert "priority_score" in recommendation
        assert "impact_count" in recommendation
        assert "action_plan" in recommendation

        assert 0 <= recommendation["priority_score"] <= 100

        assert recommendation["priority"] in [
            "critical",
            "high",
            "medium",
            "low"
        ]

        assert isinstance(
            recommendation["action_plan"],
            list
        )

        assert len(recommendation["action_plan"]) > 0

    print("\nVERIFYING PRIORITY SORTING")
    print("-" * 60)

    priority_scores = [
        recommendation["priority_score"]
        for recommendation in recommendations
    ]

    assert priority_scores == sorted(
        priority_scores,
        reverse=True
    )

    print("Recommendations are sorted by descending priority score.")

    print("\nPRIORITY SUMMARY")
    print("-" * 60)

    for recommendation in recommendations:

        print(
            f"{recommendation['title']}: "
            f"{recommendation['priority']} "
            f"({recommendation['priority_score']}/100)"
        )

    print("\nARCHITECTURE RECOMMENDATION TEST PASSED!")


if __name__ == "__main__":
    test_architecture_recommendations()
