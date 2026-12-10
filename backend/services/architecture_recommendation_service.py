
from backend.services.graph_visualization_service import (
    generate_visualization_data
)

from backend.services.graph_analytics_service import (
    analyze_graph_analytics
)

from backend.services.architecture_health_service import (
    calculate_architecture_health
)


def generate_architecture_recommendations(
    repository,
    graph=None,
    analytics=None,
    health=None,
    verbose=True
):

    if verbose:
        print("Generating architecture recommendations...")

    if graph is None:
        graph = generate_visualization_data(
            repository,
        )

    if analytics is None:
        analytics = analyze_graph_analytics(
            repository=repository,
            graph=graph,
            verbose=False
        )

    if health is None:
        health = calculate_architecture_health(
            repository=repository,
            graph=graph,
            analytics=analytics,
            verbose=False
        )

    recommendations = []

    statistics = analytics.get("statistics", {})

    total_nodes = statistics.get("total_nodes", 0)
    total_edges = statistics.get("total_edges", 0)
    isolated_count = statistics.get("isolated_components", 0)
    connected_components = statistics.get("connected_components", 0)

    if total_nodes == 0:
        recommendations.append({
            "category": "architecture",
            "severity": "high",
            "title": "No Architecture Data Available",
            "problem": "The repository graph contains no analyzed code structures.",
            "recommendation": "Index the repository and generate its codebase graph before performing architecture analysis.",
            "expected_benefit": "Enables repository architecture analysis."
        })

        return {
            "repository": repository,
            "total_recommendations": len(recommendations),
            "recommendations": recommendations
        }

    if connected_components > 1:
        recommendations.append({
            "category": "connectivity",
            "severity": "medium",
            "title": "Improve Component Connectivity",
            "problem": f"The repository contains {connected_components} disconnected components.",
            "recommendation": "Review module boundaries and identify whether shared functionality should be connected through well-defined interfaces.",
            "expected_benefit": "Improves architectural cohesion and makes dependencies easier to understand."
        })

    if isolated_count > 0:
        recommendations.append({
            "category": "isolation",
            "severity": "medium",
            "title": "Review Isolated Components",
            "problem": f"{isolated_count} components have no detected incoming or outgoing relationships.",
            "recommendation": "Check whether these components are genuinely independent, unused, or missing detectable relationships.",
            "expected_benefit": "Helps identify potentially unused code and improve dependency visibility."
        })

    if total_nodes > 1 and total_edges == 0:
        recommendations.append({
            "category": "relationships",
            "severity": "high",
            "title": "No Relationships Detected",
            "problem": "No relationships were detected between repository components.",
            "recommendation": "Review code imports, function calls, and dependency detection to improve relationship analysis.",
            "expected_benefit": "Provides a more complete representation of repository architecture."
        })

    critical_components = analytics.get(
        "critical_components",
        []
    )

    if critical_components:

        critical = critical_components[0]

        component_type = critical.get(
            "type",
            critical.get("node_type", "unknown")
        )

        if component_type == "artifact":
            recommendations.append({
                "category": "dependency",
                "severity": "medium",
                "title": "Review Critical Artifact Dependency",
                "problem": f"{critical.get('name', 'Unknown artifact')} has a high structural importance ranking.",
                "recommendation": "Review the artifact's producer and consumer relationships, and ensure its creation, storage, and loading processes are reliable.",
                "expected_benefit": "Improves artifact dependency reliability and reduces integration risks."
            })

        else:
            recommendations.append({
                "category": "dependency",
                "severity": "medium",
                "title": "Review Critical Code Component",
                "problem": f"{critical.get('name', 'Unknown')} has a high structural importance ranking.",
                "recommendation": "Review this component for excessive responsibilities and consider separating independent functionality where appropriate.",
                "expected_benefit": "Can reduce dependency concentration and improve maintainability."
            })

    metrics = health.get("metrics", {})

    covered_categories = {
        recommendation["category"]
        for recommendation in recommendations
    }

    metric_categories = {
        "connectivity": "connectivity",
        "isolation": "isolation",
        "dependency_balance": "dependency",
        "structural_organization": "connectivity"
    }

    for metric_name, metric_score in metrics.items():

        if metric_score >= 60:
            continue

        category = metric_categories.get(
            metric_name,
            "health"
        )

        if category in covered_categories:
            continue

        recommendations.append({
            "category": category,
            "severity": "high" if metric_score < 40 else "medium",
            "title": f"Improve {metric_name.replace('_', ' ').title()}",
            "problem": f"The architecture health score for {metric_name.replace('_', ' ')} is {metric_score}/100.",
            "recommendation": f"Review the repository structure and address weaknesses related to {metric_name.replace('_', ' ')}.",
            "expected_benefit": "Improves the repository's overall architecture health."
        })

        covered_categories.add(category)

    result = {
        "repository": repository,
        "total_recommendations": len(recommendations),
        "recommendations": recommendations
    }

    if verbose:
        print(
            f"Architecture recommendations generated: "
            f"{len(recommendations)}"
        )

    return result
