
import os
import json

from pyvis.network import Network

from backend.services.graph_visualization_service import (
    generate_visualization_data
)

from backend.services.impact_analysis_service import (
    analyze_node_impact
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

    print("Calculating node impact information...")

    impact_metadata = {}

    for node in graph_data["nodes"]:

        result = analyze_node_impact(
            repository=repository,
            node_id=node["id"],
            graph=graph_data,
            verbose=False
        )

        impact_metadata[node["id"]] = result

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

    for node in graph_data["nodes"]:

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
            color=NODE_COLORS.get(
                node_type,
                "#95a5a6"
            ),
            shape="dot",
            size=25
        )

    for index, edge in enumerate(graph_data["edges"]):

        edge_color = (
            "#f39c12"
            if edge["type"] == "artifact_dependency"
            else "#60a5fa"
        )

        network.add_edge(
            edge["source"],
            edge["target"],
            id=f"edge_{index}",
            label=edge.get("label", ""),
            title=edge.get("type", "relationship"),
            color=edge_color,
            arrows="to"
        )

    html_content = network.generate_html(
        notebook=False
    )

    node_metadata = {}

    for node in graph_data["nodes"]:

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

    for index, edge in enumerate(graph_data["edges"]):

        edge_metadata.append({
            "id": f"edge_{index}",
            "source": edge["source"],
            "target": edge["target"],
            "label": edge.get("label", ""),
            "type": edge.get("type", "unknown"),
            "original_color": (
                "#f39c12"
                if edge["type"] == "artifact_dependency"
                else "#60a5fa"
            )
        })

    metadata_json = json.dumps(
        node_metadata,
        ensure_ascii=True
    ).replace("</", "<\\/")

    edges_json = json.dumps(
        edge_metadata,
        ensure_ascii=True
    ).replace("</", "<\\/")

    impact_json = json.dumps(
        impact_metadata,
        ensure_ascii=True
    ).replace("</", "<\\/")

    panel_html = """
    <style>
        body {
            font-family: Arial, sans-serif;
        }

        #graph-controls {
            position: fixed;
            top: 20px;
            left: 20px;
            width: 250px;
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

        #graph-controls input[type="text"] {
            width: 94%;
            padding: 8px;
            border: none;
            border-radius: 5px;
            margin-bottom: 10px;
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

        #analyze-impact:hover {
            background: #1d4ed8;
        }

        #reset-highlighting {
            background: #7c3aed;
            width: 100%;
        }

        #reset-highlighting:hover {
            background: #6d28d9;
        }

        #impact-legend {
            margin-top: 12px;
            padding: 10px;
            background: #263449;
            border-radius: 6px;
            font-size: 12px;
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
    </style>

    <div id="graph-controls">

        <h3>Graph Explorer</h3>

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

        const detailsPanel = document.getElementById(
            "node-details"
        );

        const searchInput = document.getElementById(
            "node-search"
        );

        const nodeFilters = document.querySelectorAll(
            ".node-filter"
        );

        const functionEdges = document.getElementById(
            "function-edges"
        );

        const artifactEdges = document.getElementById(
            "artifact-edges"
        );

        const impactLegend = document.getElementById(
            "impact-legend"
        );

        let activeImpactNode = null;

        function addTextElement(parent, tag, value) {

            const element = document.createElement(tag);
            element.textContent = value;
            parent.appendChild(element);

            return element;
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

            const matchesType = enabledTypes.includes(
                node.type
            );

            const matchesSearch = (
                node.name.toLowerCase().includes(searchValue) ||
                node.file_path.toLowerCase().includes(searchValue)
            );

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

            if (!activeImpactNode) {

                return {
                    color: node.original_color,
                    opacity: 1,
                    size: 25
                };
            }

            const sets = getImpactNodeSets(activeImpactNode);

            if (nodeId === activeImpactNode) {

                return {
                    color: "#a855f7",
                    opacity: 1,
                    size: 38
                };
            }

            if (sets.direct.has(nodeId)) {

                return {
                    color: "#3498db",
                    opacity: 1,
                    size: 32
                };
            }

            if (sets.indirect.has(nodeId)) {

                return {
                    color: "#f59e0b",
                    opacity: 1,
                    size: 29
                };
            }

            return {
                color: "#64748b",
                opacity: 0.2,
                size: 18
            };
        }

        function getEdgeHighlight(edge) {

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

                return {
                    color: "#f8fafc",
                    width: 4
                };
            }

            return {
                color: "#475569",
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
                    size: highlight.size,
                    opacity: highlight.opacity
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

            document.getElementById(
                "filter-count"
            ).textContent =
                "Visible nodes: " + visibleNodes.length +
                " / " + Object.keys(nodeMetadata).length +
                " | Visible relationships: " + visibleEdges.length +
                " / " + edgeMetadata.length;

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

            addTextElement(
                detailsPanel,
                "h3",
                "Node Explorer"
            );

            addTextElement(
                detailsPanel,
                "p",
                "Click any graph node to explore its details."
            );
        }

        function addRelationshipSection(parent, title, relationships) {

            addTextElement(parent, "h4", title);

            if (relationships.length === 0) {

                addTextElement(
                    parent,
                    "p",
                    "No relationships found."
                );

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

                addTextElement(
                    parent,
                    "p",
                    "No impacts found."
                );

                return;
            }

            impacts.forEach(impact => {

                const item = document.createElement("div");

                item.className = "impact-item";

                const name = document.createElement("strong");
                name.textContent = impact.name;

                item.appendChild(name);

                addTextElement(
                    item,
                    "p",
                    "Type: " + impact.type
                );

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

            activeImpactNode = nodeId;
            impactLegend.style.display = "block";

            refreshGraphAppearance();

            addTextElement(
                detailsPanel,
                "h3",
                "Impact Analysis"
            );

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

            const resetButton = document.createElement("button");

            resetButton.textContent = "Reset Highlighting";
            resetButton.style.width = "100%";

            resetButton.onclick = resetHighlighting;

            detailsPanel.appendChild(resetButton);
        }

        function resetHighlighting() {

            activeImpactNode = null;

            impactLegend.style.display = "none";

            refreshGraphAppearance();

        }

        function showNodeDetails(nodeId) {

            const node = nodeMetadata[nodeId];

            if (!node) return;

            detailsPanel.replaceChildren();

            addTextElement(
                detailsPanel,
                "h3",
                "Node Explorer"
            );

            addTextElement(
                detailsPanel,
                "h4",
                node.name
            );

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

                addTextElement(
                    detailsPanel,
                    "p",
                    lineInfo
                );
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

                showNodeDetails(nodeId);

                showImpactAnalysis(nodeId);
            };

            detailsPanel.appendChild(impactButton);

            const closeButton = document.createElement("button");

            closeButton.textContent = "Clear Selection";

            closeButton.onclick = function() {

                network.unselectAll();

                resetHighlighting();

                showEmptyDetails();
            };

            detailsPanel.appendChild(closeButton);
        }

        searchInput.addEventListener(
            "input",
            applyFilters
        );

        nodeFilters.forEach(filter => {

            filter.addEventListener(
                "change",
                applyFilters
            );
        });

        functionEdges.addEventListener(
            "change",
            applyFilters
        );

        artifactEdges.addEventListener(
            "change",
            applyFilters
        );

        document.getElementById(
            "reset-filters"
        ).addEventListener("click", function() {

            searchInput.value = "";

            nodeFilters.forEach(filter => {
                filter.checked = true;
            });

            functionEdges.checked = true;
            artifactEdges.checked = true;

            applyFilters();
            network.fit();
        });

        document.getElementById(
            "reset-highlighting"
        ).addEventListener(
            "click",
            resetHighlighting
        );

        if (typeof network !== "undefined") {

            network.on("click", function(params) {

                if (params.nodes.length > 0) {

                    showNodeDetails(params.nodes[0]);

                }
            });
        }

        applyFilters();

    </script>
    """

    panel_html = (
        panel_html
        .replace("__NODE_METADATA__", metadata_json)
        .replace("__EDGE_METADATA__", edges_json)
        .replace("__IMPACT_METADATA__", impact_json)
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
        "Impact analysis generated for",
        len(impact_metadata),
        "nodes."
    )

    return output_path
