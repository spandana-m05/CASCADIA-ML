import pandas as pd
from models.uncertainty_estimator import estimate_uncertainty


def calculate_infrastructure_risk(graph, cascade_results, initial_failures=None):

    failure_probabilities = {
        item["node"]: item["failure_probability"]
        for item in cascade_results
    }
    if initial_failures:
        for node in initial_failures:
            failure_probabilities[node] = 1.0

    risk_data = []

    for node, data in graph.nodes(data=True):

        probability = failure_probabilities.get(node, 0)

        risk_score = (
            probability * 0.4
            + data["vulnerability"] * 0.3
            + data["criticality"] * 0.3
        ) * 100

        if risk_score >= 70:
            risk_level = "Critical"
        elif risk_score >= 50:
            risk_level = "High"
        elif risk_score >= 30:
            risk_level = "Medium"
        else:
            risk_level = "Low"

        uncertainty = estimate_uncertainty(probability)

        risk_data.append({
            "Node": node,
            "Component": data["component"],
            "Sector": data["sector"],
            "Failure Probability": probability,
            "Risk Score": round(risk_score, 2),
            "Risk Level": risk_level,
            "Lower Bound": uncertainty["lower_bound"],
            "Upper Bound": uncertainty["upper_bound"],
            "Uncertainty Level": uncertainty["uncertainty_level"]
        })

    return pd.DataFrame(risk_data).sort_values(
        by="Risk Score",
        ascending=False
    )
