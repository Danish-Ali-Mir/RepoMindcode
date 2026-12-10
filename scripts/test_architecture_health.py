
from backend.services.architecture_health_service import (
    calculate_architecture_health
)


REPOSITORY = "Danish-Ali-Mir/Machine-Learning-Projects"


def main():

    print("=" * 60)
    print("TESTING ARCHITECTURE HEALTH SCORING")
    print("=" * 60)

    result = calculate_architecture_health(REPOSITORY)

    print("\nOVERALL ARCHITECTURE HEALTH")
    print("-" * 60)

    print(f"Score: {result['overall_score']}/100")
    print(f"Grade: {result['grade']}")
    print(f"Status: {result['status']}")

    print("\nINDIVIDUAL METRICS")
    print("-" * 60)

    for metric, score in result["metrics"].items():
        print(f"{metric}: {score}/100")

    print("\nSCORE BREAKDOWN")
    print("-" * 60)

    for metric, details in result["score_breakdown"].items():

        print(
            f"{metric}: "
            f"Score={details['score']} | "
            f"Weight={details['weight']} | "
            f"Contribution={details['contribution']}"
        )

    print("\nREPOSITORY STATISTICS")
    print("-" * 60)

    for key, value in result["statistics"].items():
        print(f"{key}: {value}")

    print("\nARCHITECTURE STRENGTHS")
    print("-" * 60)

    for strength in result["strengths"]:
        print(f"+ {strength}")

    print("\nARCHITECTURE WEAKNESSES")
    print("-" * 60)

    for weakness in result["weaknesses"]:
        print(f"- {weakness}")

    print("\nRECOMMENDATIONS")
    print("-" * 60)

    for recommendation in result["recommendations"]:
        print(f"* {recommendation}")

    assert 0 <= result["overall_score"] <= 100
    assert result["grade"] in ["A", "B", "C", "D", "F"]
    assert len(result["metrics"]) == 4
    assert len(result["score_breakdown"]) == 4

    total_contribution = sum(
        item["contribution"]
        for item in result["score_breakdown"].values()
    )

    assert abs(
        total_contribution - result["overall_score"]
    ) < 0.01

    print("\nAll architecture health validations passed!")
    print("ARCHITECTURE HEALTH TEST PASSED!")


if __name__ == "__main__":
    main()
