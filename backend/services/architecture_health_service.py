
from backend.services.graph_visualization_service import (
    generate_visualization_data
)

from backend.services.graph_analytics_service import (
    analyze_graph_analytics
)


def calculate_architecture_health(
    repository,
    graph=None,
    analytics=None,
    verbose=True
):

    if verbose:
        print("Calculating architecture health score...")

    if graph is None:
        graph = generate_visualization_data(repository)

    if analytics is None:
        analytics = analyze_graph_analytics(
            repository,
            graph=graph,
            verbose=False
        )

    statistics = analytics.get("statistics", {})

    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])

    total_nodes = len(nodes)
    total_edges = len(edges)

    if total_nodes == 0:
        return {
            "repository": repository,
            "overall_score": 0,
            "grade": "F",
            "status": "No architecture data available",
            "metrics": {},
            "score_breakdown": {},
            "strengths": [],
            "weaknesses": [],
            "recommendations": [
                "Index the repository to generate architecture data."
            ]
        }

    isolated_components = analytics.get(
        "isolated_components", []
    )

    connected_components = analytics.get(
        "connected_components", []
    )

    critical_components = analytics.get(
        "critical_components", []
    )

    isolated_count = len(isolated_components)

    connected_component_count = statistics.get(
        "connected_components",
        len(connected_components)
    )

    connected_ratio = (
        (total_nodes - isolated_count) / total_nodes
    ) * 100

    connectivity_score = max(
        0,
        100 - (
            (connected_component_count - 1)
            / max(total_nodes - 1, 1)
        ) * 100
    )

    isolation_score = connected_ratio

    in_degrees = {
        node["id"]: 0
        for node in nodes
    }

    out_degrees = {
        node["id"]: 0
        for node in nodes
    }

    for edge in edges:

        source = edge.get("from")
        target = edge.get("to")

        if source in out_degrees:
            out_degrees[source] += 1

        if target in in_degrees:
            in_degrees[target] += 1

    dependency_risks = []

    for node in nodes:

        node_id = node.get("id")

        incoming = in_degrees.get(node_id, 0)
        outgoing = out_degrees.get(node_id, 0)

        total_connections = incoming + outgoing

        if total_connections > 0:

            dependency_risks.append(
                total_connections
            )

    if not dependency_risks:

        dependency_score = 100

    else:

        highest_connections = max(dependency_risks)

        concentration = (
            highest_connections / max(total_edges, 1)
        )

        dependency_score = max(
            0,
            100 - concentration * 100
        )

    if total_nodes <= 1:

        structural_score = 100

    else:

        structural_score = max(
            0,
            100 - (
                (connected_component_count - 1)
                / max(total_nodes - 1, 1)
            ) * 100
        )

    metrics = {
        "connectivity": round(connectivity_score, 2),
        "isolation": round(isolation_score, 2),
        "dependency_balance": round(dependency_score, 2),
        "structural_organization": round(structural_score, 2)
    }

    weights = {
        "connectivity": 0.30,
        "isolation": 0.25,
        "dependency_balance": 0.25,
        "structural_organization": 0.20
    }

    score_breakdown = {}

    for metric, weight in weights.items():

        contribution = metrics[metric] * weight

        score_breakdown[metric] = {
            "score": metrics[metric],
            "weight": weight,
            "contribution": round(contribution, 2)
        }

    overall_score = round(
        sum(
            item["contribution"]
            for item in score_breakdown.values()
        ),
        2
    )

    if overall_score >= 90:
        grade = "A"
        status = "Excellent"

    elif overall_score >= 80:
        grade = "B"
        status = "Very Good"

    elif overall_score >= 70:
        grade = "C"
        status = "Good"

    elif overall_score >= 60:
        grade = "D"
        status = "Needs Improvement"

    else:
        grade = "F"
        status = "Poor"

    strengths = []
    weaknesses = []
    recommendations = []

    recommendation_map = {
        "connectivity": (
            "Review disconnected modules and identify missing relationships."
        ),
        "isolation": (
            "Investigate isolated functions, classes, and modules."
        ),
        "dependency_balance": (
            "Review highly connected components and consider reducing excessive coupling."
        ),
        "structural_organization": (
            "Review disconnected architecture groups and improve module organization."
        )
    }

    for metric, score in metrics.items():

        if score >= 80:

            strengths.append(
                f"Strong {metric.replace('_', ' ')} score: {score}"
            )

        elif score < 60:

            weaknesses.append(
                f"Weak {metric.replace('_', ' ')} score: {score}"
            )

            recommendations.append(
                recommendation_map[metric]
            )

    if not recommendations:

        recommendations.append(
            "Continue monitoring architecture quality as the repository grows."
        )

    result = {
        "repository": repository,
        "overall_score": overall_score,
        "grade": grade,
        "status": status,
        "metrics": metrics,
        "score_breakdown": score_breakdown,
        "statistics": {
            "total_nodes": total_nodes,
            "total_edges": total_edges,
            "connected_components": connected_component_count,
            "isolated_components": isolated_count,
            "connected_ratio": round(connected_ratio, 2),
            "graph_density": statistics.get("graph_density", 0)
        },
        "strengths": strengths,
        "weaknesses": weaknesses,
        "recommendations": recommendations
    }

    if verbose:

        print("Architecture health calculation completed.")
        print(f"Overall Score: {overall_score}/100")
        print(f"Grade: {grade} ({status})")

    return result
