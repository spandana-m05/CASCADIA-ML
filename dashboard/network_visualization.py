
import networkx as nx
import plotly.graph_objects as go


def create_network_figure(graph, failed_nodes=None):

    if failed_nodes is None:
        failed_nodes = []

    failed_nodes = set(failed_nodes)

    # Generate consistent node positions
    positions = nx.spring_layout(
        graph,
        seed=42,
        k=1.5
    )

    # Create dependency connections
    edge_x = []
    edge_y = []

    for source, target in graph.edges():

        x0, y0 = positions[source]
        x1, y1 = positions[target]

        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        mode="lines",
        line=dict(width=1.5, color="gray"),
        hoverinfo="none",
        name="Dependencies"
    )

    # Create infrastructure nodes
    node_x = []
    node_y = []
    node_colors = []
    node_text = []

    for node in graph.nodes():

        x, y = positions[node]

        data = graph.nodes[node]

        node_x.append(x)
        node_y.append(y)

        if node in failed_nodes:
            node_colors.append("red")
            status = "FAILED"
        else:
            node_colors.append("green")
            status = "OPERATIONAL"

        node_text.append(
            f"ID: {node}<br>"
            f"Component: {data['component']}<br>"
            f"Sector: {data['sector']}<br>"
            f"Status: {status}<br>"
            f"Vulnerability: {data['vulnerability']}"
        )

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        text=[
            graph.nodes[node]["component"]
            for node in graph.nodes()
        ],
        textposition="top center",
        hovertext=node_text,
        hoverinfo="text",
        marker=dict(
            size=22,
            color=node_colors,
            line=dict(width=2, color="white")
        ),
        name="Infrastructure Components"
    )

    fig = go.Figure(
        data=[edge_trace, node_trace]
    )

    fig.update_layout(
        title="Critical Infrastructure Dependency Network",
        showlegend=True,
        height=650,
        hovermode="closest",
        margin=dict(l=20, r=20, t=60, b=20),
        xaxis=dict(showgrid=False, zeroline=False, visible=False),
        yaxis=dict(showgrid=False, zeroline=False, visible=False)
    )

    return fig
