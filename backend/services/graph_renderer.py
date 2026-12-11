
import os
import json

from pyvis.network import Network

from backend.services.graph_visualization_service import (
    generate_visualization_data
)

from backend.services.impact_analysis_service import (
    analyze_node_impact
)

from backend.services.dependency_path_visualization_service import (
    generate_dependency_path_visualization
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


NODE_COLORS = {
    "function": "#3498db",
    "class": "#2ecc71",
    "module": "#9b59b6",
    "artifact": "#e67e22"
}


def render_codebase_graph(
    repository,
    output_path="storage/graphs/codebase_graph.html"
):

    print("Rendering interactive codebase graph...")

    graph_data = generate_visualization_data(repository)

    nodes = graph_data["nodes"]
    edges = graph_data["edges"]

    print("Generating architecture insights...")

    architecture_insights = generate_architecture_insights(
        repository=repository,
        graph=graph_data,
        verbose=False
    )

    print("Calculating architecture health...")

    architecture_health = calculate_architecture_health(
        repository=repository,
        graph=graph_data,
        verbose=False
    )

    print("Generating architecture recommendations...")

    architecture_recommendations = generate_architecture_recommendations(
        repository=repository,
        graph=graph_data,
        verbose=False
    )

    print("Calculating node impact information...")

    impact_metadata = {}

    for node in nodes:

        result = analyze_node_impact(
            repository=repository,
            node_id=node["id"],
            graph=graph_data,
            verbose=False
        )

        impact_metadata[node["id"]] = result

    print("Generating dependency path information...")

    dependency_path_metadata = {}

    for source_node in nodes:

        source_id = source_node["id"]

        dependency_path_metadata[source_id] = {}

        for target_node in nodes:

            target_id = target_node["id"]

            if source_id == target_id:
                continue

            result = generate_dependency_path_visualization(
                repository=repository,
                source_id=source_id,
                target_id=target_id,
                graph=graph_data,
                max_depth=10,
                max_paths=20,
                verbose=False
            )

            if result["found"]:
                dependency_path_metadata[source_id][target_id] = result

    total_dependency_pairs = sum(
        len(targets)
        for targets in dependency_path_metadata.values()
    )

    print(
        "Dependency paths generated for",
        total_dependency_pairs,
        "source-target pairs."
    )

    output_directory = os.path.dirname(output_path)

    if output_directory:
        os.makedirs(output_directory, exist_ok=True)

    network = Network(
        height="750px",
        width="100%",
        directed=True,
        bgcolor="#111827",
        font_color="white",
        cdn_resources="in_line"
    )

    network.barnes_hut(
        gravity=-30000,
        central_gravity=0.3,
        spring_length=180,
        spring_strength=0.04
    )

    for node in nodes:

        node_type = node.get("type", "unknown")
        node_name = node.get("label", node.get("id", "Unknown"))
        file_path = node.get("file_path") or "N/A"

        network.add_node(
            node["id"],
            label=node_name,
            title=(
                f"Name: {node_name}<br>"
                f"Type: {node_type}<br>"
                f"File: {file_path}"
            ),
            color=NODE_COLORS.get(node_type, "#95a5a6"),
            shape="dot",
            size=25
        )

    for index, edge in enumerate(edges):

        edge_type = edge.get("type", "unknown")

        edge_color = (
            "#f39c12"
            if edge_type == "artifact_dependency"
            else "#60a5fa"
        )

        network.add_edge(
            edge["source"],
            edge["target"],
            id=f"edge_{index}",
            label=edge.get("label", ""),
            title=edge_type,
            color=edge_color,
            arrows="to"
        )

    html_content = network.generate_html(notebook=False)

    node_metadata = {}

    for node in nodes:

        node_metadata[node["id"]] = {
            "id": node["id"],
            "name": node.get("label", node["id"]),
            "type": node.get("type", "unknown"),
            "file_path": node.get("file_path") or "N/A",
            "start_line": node.get("start_line"),
            "end_line": node.get("end_line"),
            "original_color": NODE_COLORS.get(
                node.get("type", "unknown"),
                "#95a5a6"
            )
        }

    edge_metadata = []

    for index, edge in enumerate(edges):

        edge_type = edge.get("type", "unknown")

        edge_metadata.append({
            "id": f"edge_{index}",
            "source": edge["source"],
            "target": edge["target"],
            "label": edge.get("label", ""),
            "type": edge_type,
            "original_color": (
                "#f39c12"
                if edge_type == "artifact_dependency"
                else "#60a5fa"
            )
        })

    def serialize(data):

        return json.dumps(
            data,
            ensure_ascii=True
        ).replace("</", "<\\/")

    metadata_json = serialize(node_metadata)
    edges_json = serialize(edge_metadata)
    impact_json = serialize(impact_metadata)
    dependency_json = serialize(dependency_path_metadata)
    architecture_json = serialize(architecture_insights)
    health_json = serialize(architecture_health)
    recommendations_json = serialize(architecture_recommendations)

    panel_html = """
    <style>

        body {
            font-family: Arial, sans-serif;
        }

        #graph-controls {
            position: fixed;
            top: 20px;
            left: 20px;
            width: 270px;
            max-height: 85vh;
            overflow-y: auto;
            background: #1f2937;
            color: white;
            padding: 18px;
            border-radius: 12px;
            z-index: 9998;
            box-shadow: 0 5px 20px rgba(0,0,0,0.4);
        }

        #graph-controls h3 {
            margin-top: 0;
            color: #60a5fa;
        }

        #graph-controls h4 {
            margin-bottom: 8px;
        }

        #graph-controls input[type="text"],
        #graph-controls select {
            width: 100%;
            box-sizing: border-box;
            padding: 8px;
            border: none;
            border-radius: 5px;
            margin-bottom: 10px;
            background: #f9fafb;
            color: #111827;
        }

        #graph-controls label {
            display: block;
            margin: 8px 0;
            font-size: 13px;
            cursor: pointer;
        }

        #graph-controls button,
        #node-details button {
            background: #374151;
            color: white;
            border: none;
            padding: 8px 12px;
            border-radius: 5px;
            cursor: pointer;
            margin-top: 8px;
        }

        #graph-controls button:hover,
        #node-details button:hover {
            background: #4b5563;
        }

        #filter-count {
            font-size: 12px;
            color: #9ca3af;
            margin-top: 12px;
        }

        #node-details {
            position: fixed;
            top: 20px;
            right: 20px;
            width: 300px;
            max-height: 85vh;
            overflow-y: auto;
            background: #1f2937;
            color: white;
            padding: 20px;
            border-radius: 12px;
            font-family: Arial, sans-serif;
            z-index: 9999;
            box-shadow: 0 5px 20px rgba(0,0,0,0.4);
        }

        #node-details h3 {
            margin-top: 0;
            color: #60a5fa;
        }

        #node-details p {
            font-size: 13px;
            line-height: 1.6;
            overflow-wrap: anywhere;
        }

        #node-details .relationship {
            padding: 7px;
            margin: 5px 0;
            background: #374151;
            border-radius: 5px;
            font-size: 12px;
            overflow-wrap: anywhere;
        }

        #node-details .impact-item {
            padding: 9px;
            margin: 6px 0;
            background: #374151;
            border-left: 3px solid #f59e0b;
            border-radius: 5px;
            font-size: 12px;
            overflow-wrap: anywhere;
        }

        #node-details .impact-summary {
            background: #263449;
            padding: 10px;
            border-radius: 6px;
            margin: 10px 0;
        }

        #node-details .impact-summary p {
            margin: 5px 0;
        }

        #analyze-impact {
            background: #2563eb;
            width: 100%;
        }

        #show-dependency-path {
            background: #0d9488;
            width: 100%;
        }

        #reset-highlighting {
            background: #7c3aed;
            width: 100%;
        }

        #impact-legend {
            margin-top: 12px;
            padding: 10px;
            background: #263449;
            border-radius: 6px;
            font-size: 12px;
        }

        #architecture-insights {
            margin-top: 10px;
        }

        .insight-item {
            padding: 10px;
            margin: 8px 0;
            background: #374151;
            border-radius: 6px;
            border-left: 3px solid #60a5fa;
        }

        .insight-item.warning {
            border-left-color: #f59e0b;
        }

        .insight-item.error {
            border-left-color: #ef4444;
        }

        .insight-item.success {
            border-left-color: #22c55e;
        }

        .insight-title {
            font-size: 12px;
            font-weight: bold;
            margin-bottom: 6px;
        }

        .insight-description {
            font-size: 11px;
            line-height: 1.5;
            color: #d1d5db;
            overflow-wrap: anywhere;
        }

        .insight-meta {
            font-size: 10px;
            color: #9ca3af;
            margin-top: 7px;
        }

        .legend-item {
            margin: 7px 0;
        }

        .legend-color {
            display: inline-block;
            width: 10px;
            height: 10px;
            border-radius: 50%;
            margin-right: 7px;
        }

        #architecture-health {
            margin-top: 10px;
        }

        .health-score-card {
            background: #263449;
            padding: 12px;
            border-radius: 8px;
            text-align: center;
            margin: 10px 0;
        }

        .health-score {
            font-size: 32px;
            font-weight: bold;
            color: #60a5fa;
        }

        .health-grade {
            font-size: 18px;
            font-weight: bold;
            margin-top: 5px;
        }

        .health-status {
            font-size: 11px;
            color: #9ca3af;
            margin-top: 5px;
        }

        .health-metric {
            margin: 10px 0;
            padding: 9px;
            background: #374151;
            border-radius: 6px;
        }

        .health-metric-header {
            display: flex;
            justify-content: space-between;
            gap: 8px;
            font-size: 11px;
            margin-bottom: 7px;
        }

        .health-progress {
            height: 7px;
            background: #1f2937;
            border-radius: 5px;
            overflow: hidden;
        }

        .health-progress-fill {
            height: 100%;
            border-radius: 5px;
            background: #3b82f6;
        }

        .health-section-title {
            font-size: 12px;
            font-weight: bold;
            margin-top: 14px;
            margin-bottom: 7px;
            color: #93c5fd;
        }

        .health-item {
            padding: 8px;
            margin: 6px 0;
            background: #374151;
            border-radius: 5px;
            font-size: 11px;
            line-height: 1.5;
            overflow-wrap: anywhere;
        }

        .health-strength {
            border-left: 3px solid #22c55e;
        }

        .health-weakness {
            border-left: 3px solid #ef4444;
        }

        .health-recommendation {
            border-left: 3px solid #f59e0b;
        }

        #architecture-recommendations {
            margin-top: 10px;
        }

        .recommendation-item {
            padding: 12px;
            margin: 9px 0;
            background: #374151;
            border-radius: 7px;
            border-left: 4px solid #60a5fa;
        }

        .recommendation-item.critical {
            border-left-color: #dc2626;
        }

        .recommendation-item.high {
            border-left-color: #ef4444;
        }

        .recommendation-item.medium {
            border-left-color: #f59e0b;
        }

        .recommendation-item.low {
            border-left-color: #22c55e;
        }

        .recommendation-title {
            font-size: 13px;
            font-weight: bold;
            margin-bottom: 8px;
        }

        .recommendation-badges {
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            margin-bottom: 9px;
        }

        .recommendation-badge {
            display: inline-block;
            padding: 4px 7px;
            border-radius: 4px;
            font-size: 10px;
            font-weight: bold;
            background: #4b5563;
            color: white;
        }

        .recommendation-badge.critical,
        .recommendation-badge.high {
            background: #991b1b;
        }

        .recommendation-badge.medium {
            background: #92400e;
        }

        .recommendation-badge.low {
            background: #166534;
        }

        .recommendation-score {
            font-size: 12px;
            color: #93c5fd;
            margin: 7px 0;
        }

        .recommendation-description {
            font-size: 11px;
            line-height: 1.5;
            color: #d1d5db;
            overflow-wrap: anywhere;
            margin: 7px 0;
        }

        .recommendation-benefit {
            font-size: 11px;
            color: #86efac;
            margin-top: 8px;
            line-height: 1.5;
        }

        .recommendation-action-plan {
            margin-top: 10px;
            padding: 8px;
            background: #263449;
            border-radius: 5px;
        }

        .recommendation-action-plan summary {
            cursor: pointer;
            font-size: 11px;
            font-weight: bold;
            color: #93c5fd;
        }

        .recommendation-action-plan ol {
            padding-left: 20px;
            margin-bottom: 5px;
        }

        .recommendation-action-plan li {
            font-size: 11px;
            line-height: 1.6;
            color: #d1d5db;
            margin: 5px 0;
        }

    </style>

    <div id="graph-controls">

        <h3>Graph Explorer</h3>

        <h4>Architecture Health</h4>

        <div id="architecture-health"></div>

        <hr>

        <h4>Architecture Insights</h4>

        <p id="insight-count"
           style="font-size:12px;color:#9ca3af;">
        </p>

        <div id="architecture-insights"></div>

        <hr>

        <h4>Architecture Recommendations</h4>

        <p id="recommendation-count"
           style="font-size:12px;color:#9ca3af;">
        </p>

        <div id="architecture-recommendations"></div>

        <hr>

        <h4>Search Nodes</h4>

        <input
            type="text"
            id="node-search"
            placeholder="Search functions, classes..."
        >

        <h4>Node Categories</h4>

        <label>
            <input type="checkbox" class="node-filter" value="function" checked>
            Functions
        </label>

        <label>
            <input type="checkbox" class="node-filter" value="class" checked>
            Classes
        </label>

        <label>
            <input type="checkbox" class="node-filter" value="module" checked>
            Modules
        </label>

        <label>
            <input type="checkbox" class="node-filter" value="artifact" checked>
            Artifacts
        </label>

        <h4>Relationships</h4>

        <label>
            <input type="checkbox" id="function-edges" checked>
            Function Calls
        </label>

        <label>
            <input type="checkbox" id="artifact-edges" checked>
            Artifact Dependencies
        </label>

        <button id="reset-filters">
            Reset Filters
        </button>

        <hr>

        <h4>Dependency Path Analysis</h4>

        <label for="source-node">Source Node</label>

        <select id="source-node">
            <option value="">Select source node</option>
        </select>

        <label for="target-node">Target Node</label>

        <select id="target-node">
            <option value="">Select target node</option>
        </select>

        <button id="show-dependency-path">
            Show Dependency Path
        </button>

        <p id="path-status"></p>

        <hr>

        <button id="reset-highlighting">
            Reset Highlighting
        </button>

        <div id="impact-legend" style="display:none;">

            <strong>Impact Legend</strong>

            <div class="legend-item">
                <span class="legend-color" style="background:#a855f7;"></span>
                Selected Node
            </div>

            <div class="legend-item">
                <span class="legend-color" style="background:#3498db;"></span>
                Direct Impact
            </div>

            <div class="legend-item">
                <span class="legend-color" style="background:#f59e0b;"></span>
                Indirect Impact
            </div>

            <div class="legend-item">
                <span class="legend-color" style="background:#64748b;"></span>
                Unaffected
            </div>

        </div>

        <p id="filter-count"></p>

    </div>

    <div id="node-details">

        <h3>Node Explorer</h3>

        <p>Click any graph node to explore its details.</p>

    </div>

    <script>

        const nodeMetadata = __NODE_METADATA__;
        const edgeMetadata = __EDGE_METADATA__;
        const impactMetadata = __IMPACT_METADATA__;
        const dependencyPathMetadata = __DEPENDENCY_METADATA__;
        const architectureInsights = __ARCHITECTURE_INSIGHTS__;
        const architectureHealth = __ARCHITECTURE_HEALTH__;
        const architectureRecommendations = __ARCHITECTURE_RECOMMENDATIONS__;

        const detailsPanel = document.getElementById("node-details");
        const searchInput = document.getElementById("node-search");
        const nodeFilters = document.querySelectorAll(".node-filter");
        const functionEdges = document.getElementById("function-edges");
        const artifactEdges = document.getElementById("artifact-edges");
        const impactLegend = document.getElementById("impact-legend");
        const sourceSelect = document.getElementById("source-node");
        const targetSelect = document.getElementById("target-node");
        const pathStatus = document.getElementById("path-status");

        let activeImpactNode = null;
        let activeDependencyPath = null;

        function addTextElement(parent, tag, value) {

            const element = document.createElement(tag);
            element.textContent = value;
            parent.appendChild(element);

            return element;
        }

        function renderArchitectureHealth() {

            const container = document.getElementById(
                "architecture-health"
            );

            container.replaceChildren();

            if (!architectureHealth || !architectureHealth.metrics) {

                addTextElement(
                    container,
                    "p",
                    "Architecture health information is unavailable."
                );

                return;
            }

            const score = Number(
                architectureHealth.overall_score || 0
            );

            const grade = architectureHealth.grade || "N/A";
            const status = architectureHealth.status || "Unknown";

            const scoreCard = document.createElement("div");

            scoreCard.className = "health-score-card";

            const scoreElement = addTextElement(
                scoreCard,
                "div",
                score.toFixed(2) + "/100"
            );

            scoreElement.className = "health-score";

            const gradeElement = addTextElement(
                scoreCard,
                "div",
                "Grade " + grade
            );

            gradeElement.className = "health-grade";

            const statusElement = addTextElement(
                scoreCard,
                "div",
                status
            );

            statusElement.className = "health-status";

            container.appendChild(scoreCard);

            addTextElement(
                container,
                "div",
                "Individual Metrics"
            ).className = "health-section-title";

            const metrics = architectureHealth.metrics || {};
            const breakdown = architectureHealth.score_breakdown || {};

            Object.entries(metrics).forEach(([name, value]) => {

                const metricCard = document.createElement("div");

                metricCard.className = "health-metric";

                const header = document.createElement("div");

                header.className = "health-metric-header";

                const metricName = addTextElement(
                    header,
                    "span",
                    name.replace(/_/g, " ")
                );

                metricName.style.textTransform = "capitalize";

                addTextElement(
                    header,
                    "strong",
                    Number(value).toFixed(2) + "/100"
                );

                metricCard.appendChild(header);

                const progress = document.createElement("div");

                progress.className = "health-progress";

                const fill = document.createElement("div");

                fill.className = "health-progress-fill";

                const safeValue = Math.max(
                    0,
                    Math.min(100, Number(value) || 0)
                );

                fill.style.width = safeValue + "%";

                progress.appendChild(fill);
                metricCard.appendChild(progress);

                const details = breakdown[name];

                if (details) {

                    const breakdownText = addTextElement(
                        metricCard,
                        "div",
                        "Weight: " + details.weight +
                        " | Contribution: " + details.contribution
                    );

                    breakdownText.className = "health-breakdown";
                }

                container.appendChild(metricCard);
            });

            function renderHealthList(title, items, className, emptyMessage) {

                addTextElement(
                    container,
                    "div",
                    title
                ).className = "health-section-title";

                if (!items || items.length === 0) {

                    addTextElement(
                        container,
                        "div",
                        emptyMessage
                    ).className = "health-item";

                    return;
                }

                items.forEach(item => {

                    const element = addTextElement(
                        container,
                        "div",
                        item
                    );

                    element.className =
                        "health-item " + className;
                });
            }

            renderHealthList(
                "Strengths",
                architectureHealth.strengths,
                "health-strength",
                "No strengths identified."
            );

            renderHealthList(
                "Weaknesses",
                architectureHealth.weaknesses,
                "health-weakness",
                "No weaknesses identified."
            );

            renderHealthList(
                "Recommendations",
                architectureHealth.recommendations,
                "health-recommendation",
                "No recommendations available."
            );
        }

        function renderArchitectureInsights() {

            const container = document.getElementById(
                "architecture-insights"
            );

            const countElement = document.getElementById(
                "insight-count"
            );

            container.replaceChildren();

            const insights = architectureInsights.insights || [];

            countElement.textContent =
                "Total insights: " + insights.length;

            if (insights.length === 0) {

                addTextElement(
                    container,
                    "p",
                    "No architecture insights were generated."
                );

                return;
            }

            insights.forEach(insight => {

                const item = document.createElement("div");

                item.className = "insight-item";

                if (insight.severity === "warning") {
                    item.classList.add("warning");
                }

                if (insight.severity === "error") {
                    item.classList.add("error");
                }

                if (insight.severity === "success") {
                    item.classList.add("success");
                }

                addTextElement(
                    item,
                    "div",
                    insight.title
                ).className = "insight-title";

                addTextElement(
                    item,
                    "div",
                    insight.description
                ).className = "insight-description";

                addTextElement(
                    item,
                    "div",
                    "Category: " + insight.category +
                    " | Severity: " + insight.severity
                ).className = "insight-meta";

                container.appendChild(item);
            });
        }

        function renderArchitectureRecommendations() {

            const container = document.getElementById(
                "architecture-recommendations"
            );

            const countElement = document.getElementById(
                "recommendation-count"
            );

            container.replaceChildren();

            const recommendations = [
                ...(architectureRecommendations.recommendations || [])
            ].sort((a, b) => {
                return Number(b.priority_score || 0) -
                    Number(a.priority_score || 0);
            });

            countElement.textContent =
                "Total recommendations: " + recommendations.length;

            if (recommendations.length === 0) {

                addTextElement(
                    container,
                    "p",
                    "No architecture recommendations generated."
                );

                return;
            }

            recommendations.forEach(recommendation => {

                const item = document.createElement("div");

                const severity = String(
                    recommendation.severity || "medium"
                ).toLowerCase();

                const priority = String(
                    recommendation.priority || severity
                ).toLowerCase();

                const validLevels = [
                    "critical",
                    "high",
                    "medium",
                    "low"
                ];

                const safeSeverity = validLevels.includes(severity)
                    ? severity
                    : "medium";

                const safePriority = validLevels.includes(priority)
                    ? priority
                    : "medium";

                item.className =
                    "recommendation-item " + safePriority;

                addTextElement(
                    item,
                    "div",
                    recommendation.title || "Untitled Recommendation"
                ).className = "recommendation-title";

                const badges = document.createElement("div");

                badges.className = "recommendation-badges";

                const priorityBadge = addTextElement(
                    badges,
                    "span",
                    "Priority: " + safePriority.toUpperCase()
                );

                priorityBadge.className =
                    "recommendation-badge " + safePriority;

                const severityBadge = addTextElement(
                    badges,
                    "span",
                    "Severity: " + safeSeverity.toUpperCase()
                );

                severityBadge.className =
                    "recommendation-badge " + safeSeverity;

                addTextElement(
                    badges,
                    "span",
                    "Impact: " +
                    Number(recommendation.impact_count || 0) +
                    " component(s)"
                ).className = "recommendation-badge";

                item.appendChild(badges);

                const score = Number(
                    recommendation.priority_score || 0
                );

                addTextElement(
                    item,
                    "div",
                    "Priority Score: " + score.toFixed(0) + "/100"
                ).className = "recommendation-score";

                addTextElement(
                    item,
                    "div",
                    "Problem: " +
                    (recommendation.problem || "No problem description available.")
                ).className = "recommendation-description";

                addTextElement(
                    item,
                    "div",
                    "Suggested Solution: " +
                    (recommendation.recommendation || "No solution provided.")
                ).className = "recommendation-description";

                addTextElement(
                    item,
                    "div",
                    "Expected Benefit: " +
                    (recommendation.expected_benefit || "Not specified.")
                ).className = "recommendation-benefit";

                const actionPlan = Array.isArray(
                    recommendation.action_plan
                ) ? recommendation.action_plan : [];

                if (actionPlan.length > 0) {

                    const details = document.createElement("details");

                    details.className =
                        "recommendation-action-plan";

                    const summary = addTextElement(
                        details,
                        "summary",
                        "View Action Plan (" +
                        actionPlan.length + " steps)"
                    );

                    const orderedList = document.createElement("ol");

                    actionPlan.forEach(step => {

                        addTextElement(
                            orderedList,
                            "li",
                            String(step)
                        );

                    });

                    details.appendChild(orderedList);
                    item.appendChild(details);
                }

                container.appendChild(item);
            });
        }

        function populateNodeSelectors() {

            Object.values(nodeMetadata).forEach(node => {

                const label =
                    node.name + " (" +
                    node.type + ") - " +
                    node.file_path;

                const sourceOption = document.createElement("option");

                sourceOption.value = node.id;
                sourceOption.textContent = label;

                sourceSelect.appendChild(sourceOption);

                const targetOption = document.createElement("option");

                targetOption.value = node.id;
                targetOption.textContent = label;

                targetSelect.appendChild(targetOption);
            });
        }

        function getEnabledTypes() {

            return Array.from(nodeFilters)
                .filter(filter => filter.checked)
                .map(filter => filter.value);
        }

        function isNodeVisible(node) {

            const enabledTypes = getEnabledTypes();

            const searchValue = searchInput.value
                .trim()
                .toLowerCase();

            const matchesType = enabledTypes.includes(node.type);

            const matchesSearch =
                node.name.toLowerCase().includes(searchValue) ||
                node.file_path.toLowerCase().includes(searchValue);

            return matchesType && matchesSearch;
        }

        function isEdgeVisible(edge) {

            const sourceNode = nodeMetadata[edge.source];
            const targetNode = nodeMetadata[edge.target];

            if (!sourceNode || !targetNode) {
                return false;
            }

            if (
                !isNodeVisible(sourceNode) ||
                !isNodeVisible(targetNode)
            ) {
                return false;
            }

            if (edge.type === "artifact_dependency") {
                return artifactEdges.checked;
            }

            if (edge.type === "function_call") {
                return functionEdges.checked;
            }

            return true;
        }

        function getImpactNodeSets(nodeId) {

            const result = impactMetadata[nodeId];

            const direct = new Set();
            const indirect = new Set();

            if (!result || !result.found) {
                return {direct, indirect};
            }

            result.direct_impacts.forEach(item => {
                direct.add(item.id);
            });

            result.indirect_impacts.forEach(item => {
                indirect.add(item.id);
            });

            return {direct, indirect};
        }

        function getNodeHighlight(nodeId) {

            const node = nodeMetadata[nodeId];

            if (activeDependencyPath) {

                const pathNodes = activeDependencyPath.nodeIds;

                if (nodeId === activeDependencyPath.source) {
                    return {color: "#06b6d4", size: 38};
                }

                if (nodeId === activeDependencyPath.target) {
                    return {color: "#22c55e", size: 38};
                }

                if (pathNodes.has(nodeId)) {
                    return {color: "#f59e0b", size: 32};
                }

                return {
                    color: "rgba(100,116,139,0.20)",
                    size: 18
                };
            }

            if (!activeImpactNode) {
                return {
                    color: node.original_color,
                    size: 25
                };
            }

            const sets = getImpactNodeSets(activeImpactNode);

            if (nodeId === activeImpactNode) {
                return {color: "#a855f7", size: 38};
            }

            if (sets.direct.has(nodeId)) {
                return {color: "#3498db", size: 32};
            }

            if (sets.indirect.has(nodeId)) {
                return {color: "#f59e0b", size: 29};
            }

            return {
                color: "rgba(100,116,139,0.20)",
                size: 18
            };
        }

        function getEdgeHighlight(edge) {

            if (activeDependencyPath) {

                if (
                    activeDependencyPath.edgeKeys.has(
                        edge.source + "::" +
                        edge.type + "::" +
                        edge.target
                    )
                ) {
                    return {color: "#f8fafc", width: 5};
                }

                return {
                    color: "rgba(71,85,105,0.15)",
                    width: 1
                };
            }

            if (!activeImpactNode) {
                return {
                    color: edge.original_color,
                    width: 1
                };
            }

            const sets = getImpactNodeSets(activeImpactNode);

            const affectedNodes = new Set([
                activeImpactNode,
                ...sets.direct,
                ...sets.indirect
            ]);

            if (
                affectedNodes.has(edge.source) &&
                affectedNodes.has(edge.target)
            ) {
                return {color: "#f8fafc", width: 4};
            }

            return {
                color: "rgba(71,85,105,0.15)",
                width: 1
            };
        }

        function refreshGraphAppearance() {

            Object.values(nodeMetadata).forEach(node => {

                const highlight = getNodeHighlight(node.id);

                network.body.data.nodes.update({
                    id: node.id,
                    color: {
                        background: highlight.color,
                        border: highlight.color,
                        highlight: {
                            background: highlight.color,
                            border: "#ffffff"
                        }
                    },
                    size: highlight.size
                });
            });

            edgeMetadata.forEach(edge => {

                const highlight = getEdgeHighlight(edge);

                network.body.data.edges.update({
                    id: edge.id,
                    color: highlight.color,
                    width: highlight.width
                });
            });

            applyFilters();
        }

        function applyFilters() {

            const visibleNodes = [];

            Object.values(nodeMetadata).forEach(node => {

                const visible = isNodeVisible(node);

                network.body.data.nodes.update({
                    id: node.id,
                    hidden: !visible
                });

                if (visible) {
                    visibleNodes.push(node.id);
                }
            });

            const visibleEdges = edgeMetadata.filter(
                edge => isEdgeVisible(edge)
            );

            edgeMetadata.forEach(edge => {

                network.body.data.edges.update({
                    id: edge.id,
                    hidden: !isEdgeVisible(edge)
                });
            });

            document.getElementById("filter-count").textContent =
                "Visible nodes: " + visibleNodes.length +
                " / " + Object.keys(nodeMetadata).length +
                " | Visible relationships: " +
                visibleEdges.length + " / " + edgeMetadata.length;

            const selectedNode = network.getSelectedNodes()[0];

            if (
                selectedNode &&
                !visibleNodes.includes(selectedNode)
            ) {
                network.unselectAll();
                showEmptyDetails();
            }
        }

        function showEmptyDetails() {

            detailsPanel.replaceChildren();

            addTextElement(detailsPanel, "h3", "Node Explorer");

            addTextElement(
                detailsPanel,
                "p",
                "Click any graph node to explore its details."
            );
        }

        function addRelationshipSection(parent, title, relationships) {

            addTextElement(parent, "h4", title);

            if (relationships.length === 0) {

                addTextElement(parent, "p", "No relationships found.");

                return;
            }

            relationships.forEach(edge => {

                const item = document.createElement("div");

                item.className = "relationship";

                const otherNode =
                    title === "Outgoing Relationships"
                        ? edge.target
                        : edge.source;

                const otherMetadata = nodeMetadata[otherNode];

                const otherName = otherMetadata
                    ? otherMetadata.name
                    : otherNode;

                item.textContent =
                    otherName + " — " +
                    (edge.label || edge.type || "relationship");

                parent.appendChild(item);
            });
        }

        function addImpactItems(parent, title, impacts) {

            addTextElement(parent, "h4", title);

            if (!impacts || impacts.length === 0) {

                addTextElement(parent, "p", "No impacts found.");

                return;
            }

            impacts.forEach(impact => {

                const item = document.createElement("div");

                item.className = "impact-item";

                const name = document.createElement("strong");

                name.textContent = impact.name;

                item.appendChild(name);

                addTextElement(item, "p", "Type: " + impact.type);

                addTextElement(
                    item,
                    "p",
                    "File: " + (impact.file_path || "N/A")
                );

                addTextElement(
                    item,
                    "p",
                    "Relationship: " +
                    (impact.relationship_label || impact.relationship)
                );

                addTextElement(
                    item,
                    "p",
                    "Impact depth: " + impact.depth
                );

                parent.appendChild(item);
            });
        }

        function showImpactAnalysis(nodeId) {

            const result = impactMetadata[nodeId];

            if (!result || !result.found) {

                addTextElement(
                    detailsPanel,
                    "p",
                    "Impact analysis could not be completed."
                );

                return;
            }

            activeDependencyPath = null;
            activeImpactNode = nodeId;

            pathStatus.textContent = "";

            impactLegend.style.display = "block";

            refreshGraphAppearance();

            addTextElement(detailsPanel, "h3", "Impact Analysis");

            const summary = document.createElement("div");

            summary.className = "impact-summary";

            addTextElement(
                summary,
                "p",
                "Direct impacts: " + result.direct_impacts.length
            );

            addTextElement(
                summary,
                "p",
                "Indirect impacts: " + result.indirect_impacts.length
            );

            addTextElement(
                summary,
                "p",
                "Total affected nodes: " + result.total_impacts
            );

            addTextElement(
                summary,
                "p",
                "Maximum depth analyzed: " + result.max_depth
            );

            detailsPanel.appendChild(summary);

            addImpactItems(
                detailsPanel,
                "Direct Impacts",
                result.direct_impacts
            );

            addImpactItems(
                detailsPanel,
                "Indirect Impacts",
                result.indirect_impacts
            );
        }

        function showDependencyPath() {

            const sourceId = sourceSelect.value;
            const targetId = targetSelect.value;

            if (!sourceId || !targetId) {

                pathStatus.textContent =
                    "Please select both source and target nodes.";

                return;
            }

            if (sourceId === targetId) {

                pathStatus.textContent =
                    "Source and target must be different nodes.";

                return;
            }

            const result =
                dependencyPathMetadata[sourceId]?.[targetId];

            if (!result || !result.found) {

                activeDependencyPath = null;
                activeImpactNode = null;

                impactLegend.style.display = "none";

                refreshGraphAppearance();

                pathStatus.textContent =
                    "No dependency path found between these nodes.";

                return;
            }

            const nodeIds = new Set(
                result.nodes.map(node => node.id)
            );

            const edgeKeys = new Set(
                result.edges.map(edge =>
                    edge.source + "::" +
                    edge.relationship + "::" +
                    edge.target
                )
            );

            activeImpactNode = null;

            activeDependencyPath = {
                source: sourceId,
                target: targetId,
                nodeIds: nodeIds,
                edgeKeys: edgeKeys,
                result: result
            };

            impactLegend.style.display = "none";

            refreshGraphAppearance();

            pathStatus.textContent =
                "Found " + result.total_paths + " path(s).";

            detailsPanel.replaceChildren();

            addTextElement(detailsPanel, "h3", "Dependency Path");

            addTextElement(
                detailsPanel,
                "p",
                "Source: " + nodeMetadata[sourceId].name
            );

            addTextElement(
                detailsPanel,
                "p",
                "Target: " + nodeMetadata[targetId].name
            );

            addTextElement(
                detailsPanel,
                "p",
                "Total paths: " + result.total_paths
            );

            addTextElement(
                detailsPanel,
                "p",
                "Highlighted nodes: " + result.total_nodes
            );

            addTextElement(
                detailsPanel,
                "p",
                "Highlighted edges: " + result.total_edges
            );

            result.paths.forEach((pathData, index) => {

                addTextElement(
                    detailsPanel,
                    "h4",
                    "Path " + (index + 1)
                );

                pathData.path.forEach((node, nodeIndex) => {

                    addTextElement(
                        detailsPanel,
                        "p",
                        (nodeIndex + 1) + ". " +
                        node.name + " (" + node.type + ")"
                    );
                });

                pathData.relationships.forEach(edge => {

                    const source = nodeMetadata[edge.source];
                    const target = nodeMetadata[edge.target];

                    addTextElement(
                        detailsPanel,
                        "p",
                        (source ? source.name : edge.source) +
                        " → " +
                        (target ? target.name : edge.target) +
                        " (" + edge.relationship + ")"
                    );
                });
            });
        }

        function resetHighlighting() {

            activeImpactNode = null;
            activeDependencyPath = null;

            impactLegend.style.display = "none";
            pathStatus.textContent = "";

            refreshGraphAppearance();

            showEmptyDetails();
        }

        function showNodeDetails(nodeId) {

            const node = nodeMetadata[nodeId];

            if (!node) return;

            detailsPanel.replaceChildren();

            addTextElement(detailsPanel, "h3", "Node Explorer");
            addTextElement(detailsPanel, "h4", node.name);

            addTextElement(
                detailsPanel,
                "p",
                "Type: " + node.type
            );

            addTextElement(
                detailsPanel,
                "p",
                "File: " + node.file_path
            );

            if (
                node.start_line !== null &&
                node.start_line !== undefined
            ) {

                let lineInfo = "Start line: " + node.start_line;

                if (
                    node.end_line !== null &&
                    node.end_line !== undefined
                ) {
                    lineInfo += " | End line: " + node.end_line;
                }

                addTextElement(detailsPanel, "p", lineInfo);
            }

            const incoming = edgeMetadata.filter(
                edge =>
                    edge.target === nodeId &&
                    isEdgeVisible(edge)
            );

            const outgoing = edgeMetadata.filter(
                edge =>
                    edge.source === nodeId &&
                    isEdgeVisible(edge)
            );

            addRelationshipSection(
                detailsPanel,
                "Incoming Relationships",
                incoming
            );

            addRelationshipSection(
                detailsPanel,
                "Outgoing Relationships",
                outgoing
            );

            const impactButton = document.createElement("button");

            impactButton.id = "analyze-impact";
            impactButton.textContent = "Analyze Impact";
            impactButton.style.width = "100%";

            impactButton.onclick = function() {

                detailsPanel.replaceChildren();

                showImpactAnalysis(nodeId);
            };

            detailsPanel.appendChild(impactButton);

            const closeButton = document.createElement("button");

            closeButton.textContent = "Clear Selection";

            closeButton.onclick = function() {

                network.unselectAll();

                resetHighlighting();
            };

            detailsPanel.appendChild(closeButton);
        }

        searchInput.addEventListener("input", applyFilters);

        nodeFilters.forEach(filter => {
            filter.addEventListener("change", applyFilters);
        });

        functionEdges.addEventListener("change", applyFilters);

        artifactEdges.addEventListener("change", applyFilters);

        document.getElementById("reset-filters")
            .addEventListener("click", function() {

                searchInput.value = "";

                nodeFilters.forEach(filter => {
                    filter.checked = true;
                });

                functionEdges.checked = true;
                artifactEdges.checked = true;

                applyFilters();

                network.fit();
            });

        document.getElementById("reset-highlighting")
            .addEventListener("click", resetHighlighting);

        document.getElementById("show-dependency-path")
            .addEventListener("click", showDependencyPath);

        if (typeof network !== "undefined") {

            network.on("click", function(params) {

                if (params.nodes.length > 0) {
                    showNodeDetails(params.nodes[0]);
                }
            });
        }

        renderArchitectureHealth();
        renderArchitectureInsights();
        renderArchitectureRecommendations();
        populateNodeSelectors();
        applyFilters();

    </script>
    """

    panel_html = (
        panel_html
        .replace("__NODE_METADATA__", metadata_json)
        .replace("__EDGE_METADATA__", edges_json)
        .replace("__IMPACT_METADATA__", impact_json)
        .replace("__DEPENDENCY_METADATA__", dependency_json)
        .replace("__ARCHITECTURE_INSIGHTS__", architecture_json)
        .replace("__ARCHITECTURE_HEALTH__", health_json)
        .replace("__ARCHITECTURE_RECOMMENDATIONS__", recommendations_json)
    )

    html_content = html_content.replace(
        "</body>",
        panel_html + "\n</body>"
    )

    with open(output_path, "w", encoding="utf-8") as file:
        file.write(html_content)

    print("\nInteractive graph rendered successfully!")

    print("Output file:", output_path)

    print(
        "Architecture insights generated:",
        architecture_insights["total_insights"]
    )

    print(
        "Architecture health score:",
        architecture_health["overall_score"]
    )

    print(
        "Architecture health grade:",
        architecture_health["grade"]
    )

    print(
        "Architecture recommendations generated:",
        architecture_recommendations["total_recommendations"]
    )

    print(
        "Impact analysis generated for",
        len(impact_metadata),
        "nodes."
    )

    print(
        "Dependency paths generated for",
        total_dependency_pairs,
        "source-target pairs."
    )

    return output_path
