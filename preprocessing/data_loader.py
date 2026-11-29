
import pandas as pd
import numpy as np
from pathlib import Path


def generate_infrastructure_data(seed=42):
    """Generate reproducible simulated infrastructure data."""

    rng = np.random.default_rng(seed)

    infrastructure = [
        ("ELEC_01", "Electricity", "Power Substation", 0.85, 0, 0.95),
        ("ELEC_02", "Electricity", "Power Plant", 0.65, 1, 0.90),
        ("ELEC_03", "Electricity", "Distribution Grid", 0.75, 0, 0.85),
        ("WATER_01", "Water", "Water Treatment Plant", 0.70, 0, 0.90),
        ("WATER_02", "Water", "Water Pumping Station", 0.80, 1, 0.85),
        ("WATER_03", "Water", "Water Reservoir", 0.40, 0, 0.75),
        ("WATER_04", "Water", "Water Distribution Network", 0.65, 0, 0.80),
        ("HEALTH_01", "Healthcare", "General Hospital", 0.55, 1, 1.00),
        ("HEALTH_02", "Healthcare", "Emergency Hospital", 0.60, 1, 1.00),
        ("HEALTH_03", "Healthcare", "Medical Center", 0.45, 0, 0.75),
        ("TRANS_01", "Transportation", "Main Road", 0.70, 0, 0.85),
        ("TRANS_02", "Transportation", "Emergency Route", 0.50, 0, 0.95),
        ("TRANS_03", "Transportation", "Bridge", 0.80, 0, 0.80),
        ("COMM_01", "Communication", "Communication Tower", 0.55, 1, 0.80),
        ("COMM_02", "Communication", "Network Center", 0.60, 1, 0.85),
        ("FOOD_01", "Food", "Food Distribution Center", 0.50, 0, 0.70),
        ("SAFETY_01", "Public Safety", "Emergency Response Center", 0.45, 1, 0.95),
        ("FUEL_01", "Fuel", "Fuel Storage Facility", 0.65, 0, 0.80),
    ]

    nodes = pd.DataFrame(
        infrastructure,
        columns=[
            "node_id", "sector", "component",
            "vulnerability", "backup_available", "criticality"
        ]
    )

    nodes["rainfall_mm"] = rng.uniform(10, 250, len(nodes)).round(2)
    nodes["flood_severity"] = rng.uniform(0, 1, len(nodes)).round(3)
    nodes["operating_condition"] = rng.uniform(0.5, 1, len(nodes)).round(3)

    dependencies = [
        ("ELEC_02", "ELEC_01", 0.85),
        ("ELEC_01", "ELEC_03", 0.90),
        ("ELEC_03", "WATER_01", 0.75),
        ("ELEC_03", "WATER_02", 0.90),
        ("WATER_01", "WATER_02", 0.80),
        ("WATER_02", "WATER_03", 0.75),
        ("WATER_03", "WATER_04", 0.90),
        ("ELEC_03", "HEALTH_01", 0.85),
        ("WATER_04", "HEALTH_01", 0.80),
        ("ELEC_03", "HEALTH_02", 0.90),
        ("WATER_04", "HEALTH_02", 0.85),
        ("ELEC_03", "HEALTH_03", 0.75),
        ("TRANS_01", "TRANS_02", 0.80),
        ("TRANS_03", "TRANS_01", 0.70),
        ("TRANS_02", "HEALTH_01", 0.65),
        ("TRANS_02", "HEALTH_02", 0.80),
        ("COMM_01", "COMM_02", 0.85),
        ("COMM_02", "SAFETY_01", 0.80),
        ("ELEC_03", "COMM_01", 0.70),
        ("TRANS_01", "FOOD_01", 0.70),
        ("FUEL_01", "ELEC_02", 0.60),
        ("FUEL_01", "SAFETY_01", 0.65),
    ]

    edges = pd.DataFrame(
        dependencies,
        columns=["source", "target", "dependency_strength"]
    )

    return nodes, edges


def save_infrastructure_data():
    nodes, edges = generate_infrastructure_data()

    output_dir = Path("data/simulated")
    output_dir.mkdir(parents=True, exist_ok=True)

    nodes.to_csv(output_dir / "infrastructure_nodes.csv", index=False)
    edges.to_csv(output_dir / "infrastructure_dependencies.csv", index=False)

    print("Infrastructure dataset created successfully!")
    print(f"Total infrastructure components: {len(nodes)}")
    print(f"Total dependency connections: {len(edges)}")
    print(f"Saved in: {output_dir.resolve()}")


if __name__ == "__main__":
    save_infrastructure_data()
