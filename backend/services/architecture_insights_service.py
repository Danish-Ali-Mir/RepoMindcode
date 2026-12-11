
def generate_architecture_insights(
    repository,
    analytics=None,
    graph=None,
    verbose=True
):
    if verbose:
        print("Generating architecture insights...")

    if analytics is None:
        from backend.services.graph_analytics_service import (
            analyze_graph_analytics
        )

        analytics = analyze_graph_analytics(
            repository=repository,
            graph=graph,
            verbose=False
        )

    statistics = analytics.get("statistics", {})

    critical_components = analytics.get(
        "critical_components", []
    )

    isolated_components = analytics.get(
        "isolated_components", []
    )

    highly_connected_components = analytics.get(
        "highly_connected_components", []
    )

    connected_components = analytics.get(
        "connected_components", []
    )

    def get_component_label(item):
        name = item.get("name", "Unknown component")
        file_path = item.get("file_path")

        if file_path:
            return f"{name} ({file_path})"

        return name

    insights = []

    total_nodes = statistics.get("total_nodes", 0)
    total_edges = statistics.get("total_edges", 0)
    graph_density = statistics.get("graph_density", 0)
    component_count = statistics.get("connected_components", 0)

    if total_nodes == 0:
        insights.append({
            "category": "structure",
            "severity": "info",
            "title": "Empty repository graph",
            "description": (
                "No code structures were detected in the repository graph."
            )
        })

    else:
        if component_count > 1:
            insights.append({
                "category": "connectivity",
                "severity": "warning",
                "title": "Multiple disconnected components",
                "description": (
                    f"The repository graph contains {component_count} "
                    "separate connected components. "
                    "These groups have no detected paths connecting them."
                )
            })

        if isolated_components:
            names = [
                get_component_label(item)
                for item in isolated_components
            ]

            insights.append({
                "category": "connectivity",
                "severity": "info",
                "title": "Isolated code structures detected",
                "description": (
                    f"{len(isolated_components)} structures have no "
                    f"detected graph connections: {', '.join(names)}."
                )
            })

        if critical_components:
            critical = critical_components[0]

            insights.append({
                "category": "importance",
                "severity": "info",
                "title": "Most structurally important component",
                "description": (
                    f"{get_component_label(critical)} has the highest "
                    "betweenness centrality in the analyzed graph, "
                    "with degree centrality used as the tie-breaker. "
                    f"Degree centrality: "
                    f"{critical['degree_centrality']}; "
                    f"betweenness centrality: "
                    f"{critical['betweenness_centrality']}."
                ),
                "node_id": critical["id"]
            })

        if highly_connected_components:
            names = [
                get_component_label(item)
                for item in highly_connected_components
            ]

            insights.append({
                "category": "dependencies",
                "severity": "info",
                "title": "Highly connected structures",
                "description": (
                    "The following structures have at least two "
                    f"detected connections: {', '.join(names)}."
                )
            })

        if graph_density < 0.1 and total_nodes > 1:
            insights.append({
                "category": "complexity",
                "severity": "info",
                "title": "Low graph density",
                "description": (
                    f"The graph density is {graph_density}. "
                    "Only a relatively small proportion of possible "
                    "directed connections are present."
                )
            })

        if total_edges == 0 and total_nodes > 1:
            insights.append({
                "category": "dependencies",
                "severity": "warning",
                "title": "No detected relationships",
                "description": (
                    "The graph contains multiple nodes but no "
                    "detected relationships."
                )
            })

    if verbose:
        print("\nARCHITECTURE INSIGHTS")
        print("-" * 60)

        for index, insight in enumerate(insights, start=1):
            print(f"\n{index}. {insight['title']}")
            print(f"Category: {insight['category']}")
            print(f"Severity: {insight['severity']}")
            print(f"Description: {insight['description']}")

    return {
        "repository": repository,
        "total_insights": len(insights),
        "insights": insights
    }
