# CASCADIA-ML

### Development of a Dynamic Causal Cascade Learning Approach for Predicting and Mitigating Interdependent Critical Infrastructure Failures During Compound Disasters

## 1. Project Overview

CASCADIA-ML is an academic research prototype designed to simulate, predict, and analyze cascading failures in interconnected critical infrastructure during compound disasters.

A failure in one infrastructure sector can affect several other sectors. For example, flood damage to an electrical substation can interrupt water pumping operations, which may subsequently affect hospitals and emergency services.

The system represents these dependencies using a directed infrastructure network and dynamically adjusts dependency strengths according to disaster intensity and infrastructure conditions.

## 2. Objectives

- Model dependencies between critical infrastructure components.
- Predict multi-stage cascading failures.
- Estimate infrastructure failure risks.
- Represent uncertainty in predicted failure probabilities.
- Evaluate preventive interventions.
- Compare different disaster scenarios.
- Visualize infrastructure dependencies through an interactive dashboard.

## 3. Infrastructure Sectors

The prototype represents eight infrastructure sectors:

1. Electricity
2. Water
3. Healthcare
4. Transportation
5. Communication
6. Food Distribution
7. Public Safety
8. Fuel

## 4. Key Features

- Infrastructure dependency network visualization.
- Dynamic dependency strength adjustment.
- Multi-stage cascade prediction.
- Infrastructure risk assessment.
- Simulation-based uncertainty estimation.
- Counterfactual intervention analysis.
- Disaster scenario comparison.
- Baseline machine learning model evaluation.
- Downloadable CSV reports.

## 5. Technologies Used

- Python
- Streamlit
- Pandas
- NumPy
- Scikit-learn
- NetworkX
- Plotly
- Matplotlib

## 6. Baseline Machine Learning Models

The prototype evaluates three baseline machine learning models:

- Random Forest
- Gradient Boosting
- Support Vector Machine (SVM)

These models are evaluated using synthetically generated training data.

The proposed cascade approach uses dynamically adjusted dependency strengths and multi-stage failure propagation to simulate infrastructure failure scenarios.

## 7. System Workflow

1. Generate infrastructure data.
2. Build the infrastructure dependency graph.
3. Update dependency strengths according to disaster conditions.
4. Predict cascading infrastructure failures.
5. Estimate infrastructure risk and uncertainty.
6. Evaluate preventive interventions.
7. Compare different disaster scenarios.
8. Display results through the Streamlit dashboard.

## 8. Installation and Execution

### Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Navigate to the project folder

```bash
cd CASCADIA-ML
```

### Create a virtual environment

```bash
python -m venv venv
```

### Activate the environment on Windows

```bash
venv\Scripts\activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the application

```bash
streamlit run app.py
```

## 9. Testing

Run the automated tests using:

```bash
python -m unittest discover -s tests -v
```

The tests verify infrastructure data generation, graph construction, dependency strength calculations, cascade prediction, and risk assessment.

## 10. Research Disclaimer

CASCADIA-ML is an academic research prototype that currently uses simulated infrastructure data and rule-based dependency strength adjustments.

The baseline model training data and intervention experiments are synthetic. The uncertainty estimates are preliminary simulation-based estimates and are not calibrated against real-world observations.

Therefore, the results should be interpreted as controlled simulation outcomes rather than validated real-world disaster predictions.

## 11. Future Scope

- Integration of verified historical disaster datasets.
- Geographical infrastructure mapping.
- Improved temporal dependency learning.
- Graph Neural Network-based prediction.
- Better calibrated uncertainty estimation.
- Real-time disaster data integration.

## 12. Project Name

**CASCADIA-ML**

Dynamic Causal Cascade Learning for Critical Infrastructure Resilience.
