
import os
import json

from pyvis.network import Network

from backend.services.graph_visualization_service import (
    generate_visualization_data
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

    for edge in graph_data["edges"]:

        edge_color = (
            "#f39c12"
            if edge["type"] == "artifact_dependency"
            else "#60a5fa"
        )

        network.add_edge(
            edge["source"],
            edge["target"],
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
            "end_line": node.get("end_line")
        }

    edge_metadata = graph_data["edges"]

    metadata_json = json.dumps(
        node_metadata,
        ensure_ascii=True
    ).replace("</", "<\\/")

    edges_json = json.dumps(
        edge_metadata,
        ensure_ascii=True
    ).replace("</", "<\\/")

    panel_html = """
    <style>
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

        #node-details button {
            background: #374151;
            color: white;
            border: none;
            padding: 7px 12px;
            border-radius: 5px;
            cursor: pointer;
        }

        #node-details .relationship {
            padding: 7px;
            margin: 5px 0;
            background: #374151;
            border-radius: 5px;
            font-size: 12px;
            overflow-wrap: anywhere;
        }
    </style>

    <div id="node-details">
        <h3>Node Explorer</h3>
        <p>Click any graph node to explore its details.</p>
    </div>

    <script>
        const nodeMetadata = __NODE_METADATA__;
        const edgeMetadata = __EDGE_METADATA__;

        const detailsPanel = document.getElementById(
            "node-details"
        );

        function addTextElement(parent, tag, value) {
            const element = document.createElement(tag);
            element.textContent = value;
            parent.appendChild(element);
            return element;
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

                if (node.end_line !== null && node.end_line !== undefined) {
                    lineInfo += " | End line: " + node.end_line;
                }

                addTextElement(
                    detailsPanel,
                    "p",
                    lineInfo
                );
            }

            const incoming = edgeMetadata.filter(
                edge => edge.target === nodeId
            );

            const outgoing = edgeMetadata.filter(
                edge => edge.source === nodeId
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

            const closeButton = document.createElement("button");
            closeButton.textContent = "Clear Selection";

            closeButton.onclick = function() {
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
            };

            detailsPanel.appendChild(closeButton);
        }

        if (typeof network !== "undefined") {

            network.on("click", function(params) {

                if (params.nodes.length > 0) {
                    showNodeDetails(params.nodes[0]);
                }
            });
        }
    </script>
    """

    panel_html = (
        panel_html
        .replace("__NODE_METADATA__", metadata_json)
        .replace("__EDGE_METADATA__", edges_json)
    )

    html_content = html_content.replace(
        "</body>",
        panel_html + "\n</body>"
    )

    with open(output_path, "w", encoding="utf-8") as file:
        file.write(html_content)

    print("\nInteractive graph rendered successfully!")
    print("Output file:", output_path)

    return output_path
