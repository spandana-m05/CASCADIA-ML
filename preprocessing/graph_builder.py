
import networkx as nx
import pandas as pd


def build_infrastructure_graph(nodes_df, edges_df):
    """
    Build a directed weighted graph of interconnected
    critical infrastructure components.
    """

    graph = nx.DiGraph()

    # Add infrastructure components as nodes
    for _, row in nodes_df.iterrows():
        graph.add_node(
            row["node_id"],
            sector=row["sector"],
            component=row["component"],
            vulnerability=float(row["vulnerability"]),
            backup_available=int(row["backup_available"]),
            criticality=float(row["criticality"]),
            rainfall_mm=float(row["rainfall_mm"]),
            flood_severity=float(row["flood_severity"]),
            operating_condition=float(row["operating_condition"])
        )

    # Add dependency relationships as directed edges
    for _, row in edges_df.iterrows():
        graph.add_edge(
            row["source"],
            row["target"],
            base_strength=float(row["dependency_strength"]),
            strength=float(row["dependency_strength"])
        )

    return graph


def get_graph_summary(graph):
    return {
        "components": graph.number_of_nodes(),
        "dependencies": graph.number_of_edges(),
        "sectors": len({
            data["sector"]
            for _, data in graph.nodes(data=True)
        }),
        "is_directed": graph.is_directed()
    }
