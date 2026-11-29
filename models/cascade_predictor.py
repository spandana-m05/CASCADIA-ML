
import networkx as nx


def predict_failure_cascade(
    graph,
    initial_failures,
    rainfall_mm=100,
    flood_severity=0.5,
    threshold=0.35,
    max_steps=5
):
    """
    Predict multi-stage infrastructure failures
    using dynamic dependency strengths.
    """

    failed_nodes = set(initial_failures)
    cascade_results = []

    for step in range(1, max_steps + 1):

        newly_failed = []

        for node in graph.nodes:

            if node in failed_nodes:
                continue

            incoming = list(graph.predecessors(node))

            if not incoming:
                continue

            # Combine failure contributions from upstream nodes
            survival_probability = 1.0

            for upstream in incoming:

                if upstream not in failed_nodes:
                    continue

                edge_data = graph[upstream][node]

                dependency = edge_data.get("strength", 0)

                target_data = graph.nodes[node]

                operating_condition = target_data[
                    "operating_condition"
                ]

                failure_probability = (
                    dependency
                    * (1 - 0.4 * operating_condition)
                )

                survival_probability *= (
                    1 - failure_probability
                )

            combined_probability = (
                1 - survival_probability
            )
            print(f"Node: {node}, Probability: {combined_probability:.4f}")
            print("Threshold:", threshold)
            print("Component:", node, "Probability:", combined_probability)

            if combined_probability >= threshold:

                newly_failed.append(node)

                cascade_results.append({
                    "node": node,
                    "stage": step,
                    "failure_probability": round(
                        combined_probability, 4
                    )
                })

        if not newly_failed:
            break

        failed_nodes.update(newly_failed)

    return {
        "initial_failures": list(initial_failures),
        "total_failed": len(failed_nodes),
        "failed_nodes": list(failed_nodes),
        "cascade_results": cascade_results,
        "stages": max(
            [item["stage"] for item in cascade_results],
            default=0
        )
    }
