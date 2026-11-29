
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer

from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

from preprocessing.emdat_loader import load_emdat_data


def evaluate_baseline_models():

    # ------------------------------------------
    # LOAD REAL EM-DAT DATA
    # ------------------------------------------

    data = load_emdat_data()

    # Convert relevant columns to numeric
    data["Start Year"] = pd.to_numeric(
        data["Start Year"], errors="coerce"
    )

    data["Magnitude"] = pd.to_numeric(
        data["Magnitude"], errors="coerce"
    )

    data["Total Affected"] = pd.to_numeric(
        data["Total Affected"], errors="coerce"
    )

    # Use records where the impact was reported
    data = data.dropna(
        subset=["Start Year", "Total Affected"]
    ).copy()

    data = data[
        data["Total Affected"] >= 0
    ].copy()

    if len(data) < 100:
        raise ValueError(
            "Not enough EM-DAT records with reported affected "
            "values to train the model."
        )

    # ------------------------------------------
    # SORT BY YEAR
    # ------------------------------------------

    data = data.sort_values("Start Year").reset_index(drop=True)

    # Use the oldest 80% for training
    # and the newest 20% for testing
    split_index = int(len(data) * 0.8)

    train_data = data.iloc[:split_index].copy()
    test_data = data.iloc[split_index:].copy()

    # ------------------------------------------
    # DEFINE HIGH-IMPACT TARGET
    # ------------------------------------------

    # High impact = affected people above the
    # 75th percentile of the training records.
    impact_threshold = train_data[
        "Total Affected"
    ].quantile(0.75)

    train_data["High Impact"] = (
        train_data["Total Affected"] > impact_threshold
    ).astype(int)

    test_data["High Impact"] = (
        test_data["Total Affected"] > impact_threshold
    ).astype(int)

    # ------------------------------------------
    # SELECT FEATURES
    # ------------------------------------------

    categorical_features = [
        "Disaster Type",
        "Disaster Subtype",
        "Disaster Group",
        "Disaster Subgroup",
        "Country",
        "Magnitude Scale"
    ]

    numeric_features = [
        "Start Year",
        "Magnitude"
    ]

    # Keep only columns available in this dataset
    categorical_features = [
        column for column in categorical_features
        if column in data.columns
    ]

    numeric_features = [
        column for column in numeric_features
        if column in data.columns
    ]

    feature_columns = (
        categorical_features + numeric_features
    )

    X_train = train_data[feature_columns]
    X_test = test_data[feature_columns]

    y_train = train_data["High Impact"]
    y_test = test_data["High Impact"]

    # ------------------------------------------
    # PREPROCESSING
    # ------------------------------------------

    categorical_pipeline = Pipeline([
        (
            "imputer",
            SimpleImputer(
                strategy="most_frequent"
            )
        ),
        (
            "encoder",
            OneHotEncoder(
                handle_unknown="ignore"
            )
        )
    ])

    numeric_pipeline = Pipeline([
        (
            "imputer",
            SimpleImputer(
                strategy="median"
            )
        ),
        (
            "scaler",
            StandardScaler()
        )
    ])

    preprocessing = ColumnTransformer([
        (
            "categorical",
            categorical_pipeline,
            categorical_features
        ),
        (
            "numeric",
            numeric_pipeline,
            numeric_features
        )
    ])

    # ------------------------------------------
    # MODELS
    # ------------------------------------------

    models = {
        "Random Forest": RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            class_weight="balanced"
        ),

        "Gradient Boosting": GradientBoostingClassifier(
            random_state=42
        ),

        "SVM": SVC(
            class_weight="balanced",
            random_state=42
        )
    }

    # ------------------------------------------
    # TRAIN AND EVALUATE
    # ------------------------------------------

    results = []

    for model_name, model in models.items():

        pipeline = Pipeline([
            ("preprocessing", preprocessing),
            ("model", model)
        ])

        pipeline.fit(
            X_train,
            y_train
        )

        predictions = pipeline.predict(
            X_test
        )

        results.append({
            "Model": model_name,
            "Accuracy": accuracy_score(
                y_test, predictions
            ),
            "Precision": precision_score(
                y_test,
                predictions,
                zero_division=0
            ),
            "Recall": recall_score(
                y_test,
                predictions,
                zero_division=0
            ),
            "F1 Score": f1_score(
                y_test,
                predictions,
                zero_division=0
            )
        })

    return results
