
from models.dependency_learning import update_dependency_strength
from models.cascade_predictor import predict_failure_cascade


def evaluate_intervention(
    graph,
    initial_failures,
    rainfall_mm=200,
    flood_severity=0.8,
    interventions=None
):
    """
    Compare baseline cascade with preventive interventions.
    """

    if interventions is None:
        interventions = {}

    # Create independent copies of the infrastructure graph
    baseline_graph = graph.copy()
    protected_graph = graph.copy()

    # Baseline simulation
    update_dependency_strength(
        baseline_graph, rainfall_mm, flood_severity
    )

    baseline = predict_failure_cascade(
        baseline_graph,
        initial_failures,
        rainfall_mm,
        flood_severity
    )

    # Apply preventive interventions
    for node, action in interventions.items():

        if node not in protected_graph:
            continue

        if action == "backup_generator":
            protected_graph.nodes[node]["backup_available"] = 1
            protected_graph.nodes[node]["vulnerability"] *= 0.5

        elif action == "infrastructure_protection":
            protected_graph.nodes[node]["vulnerability"] *= 0.5

        elif action == "alternative_supply":
            for predecessor in protected_graph.predecessors(node):
                protected_graph[predecessor][node]["base_strength"] *= 0.5

    # Intervention simulation
    update_dependency_strength(
        protected_graph, rainfall_mm, flood_severity
    )

    improved = predict_failure_cascade(
        protected_graph,
        initial_failures,
        rainfall_mm,
        flood_severity
    )

    baseline_failures = baseline["total_failed"]
    improved_failures = improved["total_failed"]

    reduction = (
        (baseline_failures - improved_failures)
        / baseline_failures * 100
        if baseline_failures > 0 else 0
    )

    return {
        "baseline": baseline,
        "intervention": improved,
        "baseline_failed_count": baseline_failures,
        "intervention_failed_count": improved_failures,
        "failures_prevented": max(
            0, baseline_failures - improved_failures
        ),
        "risk_reduction_percentage": round(reduction, 2),
        "interventions_applied": interventions
    }
