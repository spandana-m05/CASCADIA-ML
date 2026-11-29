
def update_dependency_strength(graph, rainfall_mm, flood_severity):
    """
    Dynamically adjust infrastructure dependency strengths
    according to disaster intensity and component conditions.
    """

    for source, target, data in graph.edges(data=True):

        base_strength = data["base_strength"]

        source_data = graph.nodes[source]
        target_data = graph.nodes[target]

        # Calculate disaster intensity
        rainfall_factor = min(rainfall_mm / 250.0, 1.0)
        flood_factor = flood_severity

        # Consider target vulnerability
        vulnerability = target_data["vulnerability"]

        # Consider backup availability
        backup = target_data["backup_available"]

        # Calculate dynamic dependency strength
        disaster_effect = (
            0.30 * rainfall_factor
            + 0.40 * flood_factor
            + 0.30 * vulnerability
        )

        backup_factor = 0.25 if backup else 1.0
        dynamic_strength = (
    base_strength
    * (1 + 0.50 * disaster_effect)
    * backup_factor
)

        # Keep probability within valid range
        data["strength"] = min(dynamic_strength, 1.0)

    return graph
