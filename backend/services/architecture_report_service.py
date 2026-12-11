
import json
import re
from pathlib import Path
from datetime import datetime, timezone

from backend.services.graph_visualization_service import (
    generate_visualization_data
)

from backend.services.graph_analytics_service import (
    analyze_graph_analytics
)

from backend.services.architecture_insights_service import (
    generate_architecture_insights
)

from backend.services.architecture_health_service import (
    calculate_architecture_health
)

from backend.services.architecture_recommendation_service import (
    generate_architecture_recommendations
)


REPORT_DIR = Path("storage/reports")


def generate_architecture_report(repository, graph=None, verbose=True):

    if verbose:
        print("Generating repository architecture report...")

    if graph is None:
        graph = generate_visualization_data(repository)

    analytics = analyze_graph_analytics(
        repository,
        graph=graph,
        verbose=False
    )

    architecture = generate_architecture_insights(
        repository,
        analytics=analytics,
        graph=graph,
        verbose=False
    )

    health = calculate_architecture_health(
        repository,
        graph=graph,
        analytics=analytics,
        verbose=False
    )

    recommendations_data = generate_architecture_recommendations(
        repository=repository,
        graph=graph,
        analytics=analytics,
        health=health,
        verbose=False
    )

    statistics = analytics.get("statistics", {})

    critical_components = analytics.get("critical_components", [])
    isolated_components = analytics.get("isolated_components", [])
    highly_connected_components = analytics.get(
        "highly_connected_components", []
    )
    connected_components = analytics.get("connected_components", [])

    insights = architecture.get("insights", [])

    recommendations = recommendations_data.get(
        "recommendations", []
    )

    report = {
        "repository": repository,
        "generated_at": datetime.now(timezone.utc).isoformat(),

        "overview": {
            "total_nodes": statistics.get("total_nodes", 0),
            "total_edges": statistics.get("total_edges", 0),
            "connected_components": statistics.get(
                "connected_components",
                len(connected_components)
            ),
            "graph_density": statistics.get("graph_density", 0),
            "average_connections": statistics.get(
                "average_connections", 0
            )
        },

        "architecture_health": health,

        "critical_components": critical_components,
        "isolated_components": isolated_components,
        "highly_connected_components": highly_connected_components,
        "connected_components": connected_components,

        "architecture_insights": insights,

        "architecture_recommendations": recommendations,

        "summary": {
            "total_insights": len(insights),
            "total_recommendations": len(recommendations),
            "total_critical_components": len(critical_components),
            "total_isolated_components": len(isolated_components),
            "total_highly_connected_components": len(
                highly_connected_components
            ),
            "architecture_score": health["overall_score"],
            "architecture_grade": health["grade"]
        }
    }

    if verbose:
        print("Architecture report generated successfully.")
        print("Total architecture insights:", len(insights))
        print("Total architecture recommendations:", len(recommendations))

    return report


def export_architecture_report(report, formats=None, verbose=True):

    if formats is None:
        formats = ["json", "markdown"]

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    repository = report.get("repository", "unknown")

    safe_name = re.sub(
        r"[^a-zA-Z0-9_-]+",
        "_",
        repository
    )

    exported_files = {}

    if "json" in formats:

        json_path = REPORT_DIR / (
            f"{safe_name}_architecture_report.json"
        )

        with open(json_path, "w", encoding="utf-8") as file:
            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

        exported_files["json"] = str(json_path)

    if "markdown" in formats:

        markdown_path = REPORT_DIR / (
            f"{safe_name}_architecture_report.md"
        )

        markdown_content = generate_markdown_report(report)

        with open(markdown_path, "w", encoding="utf-8") as file:
            file.write(markdown_content)

        exported_files["markdown"] = str(markdown_path)

    if verbose:

        print("\nArchitecture report exported successfully.")

        for file_format, file_path in exported_files.items():
            print(f"{file_format.upper()}: {file_path}")

    return exported_files


def generate_markdown_report(report):

    overview = report.get("overview", {})
    summary = report.get("summary", {})
    health = report.get("architecture_health", {})

    lines = [
        "# Repository Architecture Report",
        "",
        f"**Repository:** {report.get('repository', 'Unknown')}",
        f"**Generated At:** {report.get('generated_at', 'Unknown')}",
        "",
        "## 1. Architecture Overview",
        "",
        f"- Total Nodes: {overview.get('total_nodes', 0)}",
        f"- Total Edges: {overview.get('total_edges', 0)}",
        f"- Connected Components: {overview.get('connected_components', 0)}",
        f"- Graph Density: {overview.get('graph_density', 0)}",
        f"- Average Connections: {overview.get('average_connections', 0)}",
        "",
        "## 2. Architecture Health",
        "",
        f"**Overall Score:** {health.get('overall_score', 0)}/100",
        f"**Grade:** {health.get('grade', 'N/A')}",
        f"**Status:** {health.get('status', 'Unknown')}",
        "",
        "### Health Metrics",
        ""
    ]

    for metric, score in health.get("metrics", {}).items():

        lines.append(
            f"- {metric.replace('_', ' ').title()}: {score}/100"
        )

    lines.extend([
        "",
        "### Score Breakdown",
        ""
    ])

    for metric, details in health.get("score_breakdown", {}).items():

        lines.append(
            f"- {metric.replace('_', ' ').title()}: "
            f"{details['score']} × {details['weight']} "
            f"= {details['contribution']}"
        )

    lines.extend([
        "",
        "### Architecture Strengths",
        ""
    ])

    for strength in health.get("strengths", []):
        lines.append(f"- {strength}")

    lines.extend([
        "",
        "### Architecture Weaknesses",
        ""
    ])

    for weakness in health.get("weaknesses", []):
        lines.append(f"- {weakness}")

    lines.extend([
        "",
        "### Health Recommendations",
        ""
    ])

    for recommendation in health.get("recommendations", []):
        lines.append(f"- {recommendation}")

    lines.extend([
        "",
        "## 3. Critical Components",
        ""
    ])

    for component in report.get("critical_components", []):

        lines.append(
            f"### {component.get('name', 'Unknown')}"
        )

        file_path = component.get("file_path")

        if file_path:
            lines.append(f"- File: {file_path}")

        lines.extend([
            f"- Degree Centrality: {component.get('degree_centrality', 0)}",
            f"- Betweenness Centrality: {component.get('betweenness_centrality', 0)}",
            f"- Closeness Centrality: {component.get('closeness_centrality', 0)}",
            ""
        ])

    lines.extend([
        "## 4. Isolated Components",
        ""
    ])

    for component in report.get("isolated_components", []):

        if isinstance(component, dict):

            name = component.get("name", "Unknown")
            file_path = component.get("file_path")

            lines.append(f"- {name}")

            if file_path:
                lines.append(f"  - File: {file_path}")

        else:
            lines.append(f"- {component}")

    lines.extend([
        "",
        "## 5. Highly Connected Components",
        ""
    ])

    for component in report.get("highly_connected_components", []):

        if isinstance(component, dict):

            name = component.get("name", "Unknown")
            file_path = component.get("file_path")

            lines.append(f"- {name}")

            if file_path:
                lines.append(f"  - File: {file_path}")

        else:
            lines.append(f"- {component}")

    lines.extend([
        "",
        "## 6. Architecture Insights",
        ""
    ])

    for insight in report.get("architecture_insights", []):

        lines.extend([
            f"### [{insight.get('severity', 'info').upper()}] "
            f"{insight.get('title', 'Untitled')}",
            "",
            insight.get("description", ""),
            ""
        ])

    lines.extend([
        "",
        "## 7. Architecture Recommendations",
        "",
        f"**Total Recommendations:** "
        f"{summary.get('total_recommendations', 0)}",
        ""
    ])

    recommendations = report.get(
        "architecture_recommendations", []
    )

    if not recommendations:

        lines.append("No architecture recommendations generated.")

    for index, recommendation in enumerate(recommendations, start=1):

        priority = recommendation.get("priority", "N/A")
        priority_score = recommendation.get("priority_score", "N/A")
        impact_count = recommendation.get("impact_count", "N/A")
        action_plan = recommendation.get("action_plan", [])

        lines.extend([
            f"### {index}. {recommendation.get('title', 'Untitled')}",
            "",
            f"**Priority:** {str(priority).upper()}",
            "",
            f"**Priority Score:** {priority_score}/100",
            "",
            f"**Severity:** {recommendation.get('severity', 'N/A').upper()}",
            "",
            f"**Estimated Impact:** {impact_count} component(s)",
            "",
            f"**Problem:** {recommendation.get('problem', 'N/A')}",
            "",
            f"**Suggested Solution:** "
            f"{recommendation.get('recommendation', 'N/A')}",
            "",
            f"**Expected Benefit:** "
            f"{recommendation.get('expected_benefit', 'N/A')}",
            "",
            "**Action Plan:**",
            ""
        ])

        if action_plan:
            for step_number, step in enumerate(action_plan, start=1):
                lines.append(f"{step_number}. {step}")
        else:
            lines.append("No action plan available.")

        lines.append("")

    lines.extend([
        "## 8. Report Summary",
        "",
        f"- Total Insights: {summary.get('total_insights', 0)}",
        f"- Total Recommendations: {summary.get('total_recommendations', 0)}",
        f"- Critical Components: {summary.get('total_critical_components', 0)}",
        f"- Isolated Components: {summary.get('total_isolated_components', 0)}",
        f"- Highly Connected Components: {summary.get('total_highly_connected_components', 0)}",
        f"- Architecture Score: {summary.get('architecture_score', 0)}/100",
        f"- Architecture Grade: {summary.get('architecture_grade', 'N/A')}",
        "",
        "---",
        "*Generated by RepoMindcode*"
    ])

    return "\n".join(lines)
