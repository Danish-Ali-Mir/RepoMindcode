
import networkx as nx


def analyze_graph_analytics(repository, graph=None, verbose=True):

    if verbose:
        print("Analyzing advanced graph analytics...")

    if graph is None:
        from backend.services.graph_visualization_service import (
            generate_visualization_data
        )

        graph = generate_visualization_data(repository)

    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])

    directed_graph = nx.DiGraph()

    for node in nodes:
        directed_graph.add_node(
            node["id"],
            name=node.get("label", node.get("name", node["id"])),
            type=node.get("type", "unknown"),
            file_path=node.get("file_path")
        )

    for edge in edges:
        source = edge.get("source")
        target = edge.get("target")

        if source in directed_graph and target in directed_graph:
            directed_graph.add_edge(source, target)

    degree_centrality = nx.degree_centrality(directed_graph)

    betweenness_centrality = nx.betweenness_centrality(
        directed_graph,
        normalized=True
    )

    closeness_centrality = nx.closeness_centrality(
        directed_graph
    )

    node_analytics = []

    for node_id, data in directed_graph.nodes(data=True):

        incoming = directed_graph.in_degree(node_id)
        outgoing = directed_graph.out_degree(node_id)

        node_analytics.append({
            "id": node_id,
            "name": data["name"],
            "type": data["type"],
            "file_path": data["file_path"],
            "incoming_connections": incoming,
            "outgoing_connections": outgoing,
            "total_connections": incoming + outgoing,
            "degree_centrality": round(
                degree_centrality[node_id], 4
            ),
            "betweenness_centrality": round(
                betweenness_centrality[node_id], 4
            ),
            "closeness_centrality": round(
                closeness_centrality[node_id], 4
            )
        })

    critical_components = sorted(
        node_analytics,
        key=lambda item: (
            item["betweenness_centrality"],
            item["degree_centrality"]
        ),
        reverse=True
    )

    isolated_components = [
        item for item in node_analytics
        if item["total_connections"] == 0
    ]

    highly_connected_components = [
        item for item in node_analytics
        if item["total_connections"] >= 2
    ]

    connected_components = [
        list(component)
        for component in nx.weakly_connected_components(
            directed_graph
        )
    ]

    total_nodes = directed_graph.number_of_nodes()
    total_edges = directed_graph.number_of_edges()

    possible_edges = total_nodes * (total_nodes - 1)

    graph_density = (
        total_edges / possible_edges
        if possible_edges > 0
        else 0
    )

    average_connections = (
        sum(item["total_connections"] for item in node_analytics)
        / total_nodes
        if total_nodes > 0
        else 0
    )

    analytics = {
        "repository": repository,
        "statistics": {
            "total_nodes": total_nodes,
            "total_edges": total_edges,
            "graph_density": round(graph_density, 4),
            "average_connections": round(average_connections, 2),
            "isolated_components": len(isolated_components),
            "highly_connected_components": len(
                highly_connected_components
            ),
            "connected_components": len(connected_components)
        },
        "critical_components": critical_components,
        "isolated_components": isolated_components,
        "highly_connected_components": highly_connected_components,
        "connected_components": connected_components,
        "node_analytics": node_analytics
    }

    if verbose:
        print("\nADVANCED GRAPH ANALYTICS SUMMARY")
        print("-" * 50)

        for key, value in analytics["statistics"].items():
            print(f"{key.replace('_', ' ').title()}: {value}")

        print("\nTOP CRITICAL COMPONENTS")
        print("-" * 50)

        for component in critical_components[:5]:
            print(
                f"{component['name']} | "
                f"File: {component.get('file_path') or 'Unknown'} | "
                f"Degree: {component['degree_centrality']} | "
                f"Betweenness: {component['betweenness_centrality']} | "
                f"Closeness: {component['closeness_centrality']}"
            )

    return analytics
