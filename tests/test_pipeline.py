
import unittest

from preprocessing.data_loader import generate_infrastructure_data
from preprocessing.graph_builder import build_infrastructure_graph
from models.dependency_learning import update_dependency_strength
from models.cascade_predictor import predict_failure_cascade
from models.ccl_model import calculate_infrastructure_risk


class TestCascadiaPipeline(unittest.TestCase):

    def setUp(self):
        self.nodes, self.edges = generate_infrastructure_data()

        self.graph = build_infrastructure_graph(
            self.nodes,
            self.edges
        )

    def test_infrastructure_data(self):
        self.assertEqual(len(self.nodes), 18)
        self.assertEqual(len(self.edges), 22)
        self.assertEqual(self.nodes["sector"].nunique(), 8)

    def test_graph_creation(self):
        self.assertEqual(self.graph.number_of_nodes(), 18)
        self.assertEqual(self.graph.number_of_edges(), 22)

    def test_dependency_learning(self):
        update_dependency_strength(
            self.graph,
            rainfall_mm=200,
            flood_severity=0.8
        )

        for source, target, data in self.graph.edges(data=True):
            self.assertGreaterEqual(data["strength"], 0)
            self.assertLessEqual(data["strength"], 1)

    def test_cascade_prediction(self):
        update_dependency_strength(
            self.graph,
            rainfall_mm=200,
            flood_severity=0.8
        )

        results = predict_failure_cascade(
            self.graph,
            initial_failures=["ELEC_01"],
            rainfall_mm=200,
            flood_severity=0.8
        )

        self.assertIn("ELEC_01", results["failed_nodes"])
        self.assertGreaterEqual(results["stages"], 0)

    def test_risk_assessment(self):
        update_dependency_strength(
            self.graph,
            rainfall_mm=200,
            flood_severity=0.8
        )

        results = predict_failure_cascade(
            self.graph,
            initial_failures=["ELEC_01"],
            rainfall_mm=200,
            flood_severity=0.8
        )

        risk_df = calculate_infrastructure_risk(
            self.graph,
            results["cascade_results"]
        )

        self.assertEqual(len(risk_df), 18)

        self.assertIn("Risk Score", risk_df.columns)
        self.assertIn("Lower Bound", risk_df.columns)
        self.assertIn("Upper Bound", risk_df.columns)
        self.assertIn("Uncertainty Level", risk_df.columns)


if __name__ == "__main__":
    unittest.main()
