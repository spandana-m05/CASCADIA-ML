import numpy as np


def estimate_uncertainty(failure_probability, samples=1000):

    probability = np.clip(failure_probability, 0, 1)

    simulations = np.random.normal(
        loc=probability,
        scale=0.10,
        size=samples
    )

    simulations = np.clip(simulations, 0, 1)

    lower_bound = np.percentile(simulations, 5)
    upper_bound = np.percentile(simulations, 95)

    uncertainty_width = upper_bound - lower_bound

    if uncertainty_width < 0.20:
        uncertainty_level = "Low"
    elif uncertainty_width < 0.35:
        uncertainty_level = "Medium"
    else:
        uncertainty_level = "High"

    return {
        "predicted_probability": round(float(probability), 4),
        "lower_bound": round(float(lower_bound), 4),
        "upper_bound": round(float(upper_bound), 4),
        "uncertainty_width": round(float(uncertainty_width), 4),
        "uncertainty_level": uncertainty_level
    }