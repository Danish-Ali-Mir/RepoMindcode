
import os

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

    graph_data = generate_visualization_data(
        repository
    )

    # Create output directory
    os.makedirs(
        os.path.dirname(output_path),
        exist_ok=True
    )

    # Initialize PyVis network
    network = Network(
        height="750px",
        width="100%",
        directed=True,
        bgcolor="#111827",
        font_color="white"
    )

    # Configure interactive physics
    network.barnes_hut(
        gravity=-30000,
        central_gravity=0.3,
        spring_length=180,
        spring_strength=0.04
    )

    # Add graph nodes
    for node in graph_data["nodes"]:

        node_type = node["type"]

        network.add_node(
            node["id"],
            label=node["label"],
            title=(
                f'Type: {node_type}<br>'
                f'File: {node["file_path"] or "N/A"}'
            ),
            color=NODE_COLORS.get(
                node_type,
                "#95a5a6"
            ),
            shape="dot",
            size=25
        )

    # Add graph edges
    for edge in graph_data["edges"]:

        edge_color = (
            "#f39c12"
            if edge["type"] == "artifact_dependency"
            else "#60a5fa"
        )

        network.add_edge(
            edge["source"],
            edge["target"],
            label=edge["label"],
            title=edge["type"],
            color=edge_color,
            arrows="to"
        )

    # Generate interactive HTML
    network.write_html(
        output_path,
        notebook=False
    )

    print("\nGraph rendered successfully!")
    print("Output file:", output_path)

    return output_path
