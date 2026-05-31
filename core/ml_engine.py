"""
ML Engine Module — Model training, evaluation, AutoML, and explainability.

WHY THIS FILE EXISTS:
- Decouples ML logic from the Streamlit UI.
- Adds AutoML (try multiple models automatically) and SHAP explainability.
- Returns structured results that the AI layer can interpret.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor, GradientBoostingClassifier, GradientBoostingRegressor
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.metrics import (
    classification_report, accuracy_score, mean_squared_error,
    r2_score, f1_score, confusion_matrix
)
from sklearn.preprocessing import LabelEncoder
import warnings

warnings.filterwarnings("ignore")


def _detect_task_type(y: pd.Series) -> str:
    """Auto-detect if this is a classification or regression task."""
    if y.dtype == "object" or y.dtype.name == "category" or y.nunique() <= 20:
        return "classification"
    return "regression"


def _prepare_data(df: pd.DataFrame, target_column: str):
    """Prepare features and target, handling categorical encoding."""
    df = df.copy()
    y = df[target_column]
    X = df.drop(columns=[target_column])

    # Encode categorical features
    for col in X.select_dtypes(include=["object", "category"]).columns:
        le = LabelEncoder()
        X[col] = le.fit_transform(X[col].astype(str))

    # Encode categorical target for classification
    target_encoder = None
    if y.dtype == "object" or y.dtype.name == "category":
        target_encoder = LabelEncoder()
        y = pd.Series(target_encoder.fit_transform(y.astype(str)), name=target_column)

    # Drop remaining non-numeric
    X = X.select_dtypes(include=["number"])

    # Fill any NaNs
    X = X.fillna(X.median())
    y = y.fillna(y.mode().iloc[0] if not y.mode().empty else 0)

    return X, y, target_encoder


def train_model(df: pd.DataFrame, target_column: str, model_name: str = "auto",
                test_size: float = 0.2) -> dict:
    """
    Train a single ML model and return evaluation results.

    Args:
        df: Full DataFrame (features + target).
        target_column: Name of the target column.
        model_name: "logistic", "random_forest", "gradient_boosting", "decision_tree", or "auto"
        test_size: Fraction of data for testing.

    Returns:
        dict with: model, accuracy/r2, report, feature_importances, predictions
    """
    X, y, target_encoder = _prepare_data(df, target_column)
    task_type = _detect_task_type(y)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=42
    )

    # Select model
    model = _get_model(model_name, task_type)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    # Evaluate
    result = {
        "model_name": model.__class__.__name__,
        "task_type": task_type,
        "feature_names": X.columns.tolist(),
    }

    if task_type == "classification":
        result["accuracy"] = round(accuracy_score(y_test, y_pred), 4)
        result["f1_score"] = round(f1_score(y_test, y_pred, average="weighted", zero_division=0), 4)
        result["report"] = classification_report(y_test, y_pred, zero_division=0)
        result["confusion_matrix"] = confusion_matrix(y_test, y_pred).tolist()
    else:
        result["r2_score"] = round(r2_score(y_test, y_pred), 4)
        result["rmse"] = round(np.sqrt(mean_squared_error(y_test, y_pred)), 4)

    # Feature importances
    if hasattr(model, "feature_importances_"):
        importances = model.feature_importances_
        result["feature_importances"] = dict(
            sorted(zip(X.columns, importances), key=lambda x: x[1], reverse=True)
        )
    elif hasattr(model, "coef_"):
        coefs = np.abs(model.coef_).flatten() if model.coef_.ndim > 1 else np.abs(model.coef_)
        if len(coefs) == len(X.columns):
            result["feature_importances"] = dict(
                sorted(zip(X.columns, coefs), key=lambda x: x[1], reverse=True)
            )

    result["model"] = model
    return result


def auto_ml(df: pd.DataFrame, target_column: str, test_size: float = 0.2) -> dict:
    """
    AutoML: Try multiple models and pick the best one.

    WHY: Users don't need to know which model to pick.
    We try several and return results ranked by performance.
    """
    X, y, _ = _prepare_data(df, target_column)
    task_type = _detect_task_type(y)

    if task_type == "classification":
        models = {
            "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
            "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),
            "Gradient Boosting": GradientBoostingClassifier(n_estimators=100, random_state=42),
            "Decision Tree": DecisionTreeClassifier(random_state=42),
        }
        scoring = "accuracy"
    else:
        models = {
            "Linear Regression": LinearRegression(),
            "Random Forest": RandomForestRegressor(n_estimators=100, random_state=42),
            "Gradient Boosting": GradientBoostingRegressor(n_estimators=100, random_state=42),
            "Decision Tree": DecisionTreeRegressor(random_state=42),
        }
        scoring = "r2"

    results = []
    for name, model in models.items():
        try:
            scores = cross_val_score(model, X, y, cv=min(5, len(X)), scoring=scoring)
            results.append({
                "model_name": name,
                "mean_score": round(scores.mean(), 4),
                "std_score": round(scores.std(), 4),
                "scores": scores.round(4).tolist(),
            })
        except Exception:
            continue

    results.sort(key=lambda x: x["mean_score"], reverse=True)

    # Train the best model fully
    best_name = results[0]["model_name"] if results else "Random Forest"
    best_result = train_model(df, target_column, _model_key(best_name, task_type), test_size)

    return {
        "task_type": task_type,
        "scoring": scoring,
        "rankings": results,
        "best_model": best_result,
    }


def _get_model(name: str, task_type: str):
    """Get a sklearn model instance by name and task type."""
    classifiers = {
        "logistic": LogisticRegression(max_iter=1000, random_state=42),
        "random_forest": RandomForestClassifier(n_estimators=100, random_state=42),
        "gradient_boosting": GradientBoostingClassifier(n_estimators=100, random_state=42),
        "decision_tree": DecisionTreeClassifier(random_state=42),
    }
    regressors = {
        "linear": LinearRegression(),
        "random_forest": RandomForestRegressor(n_estimators=100, random_state=42),
        "gradient_boosting": GradientBoostingRegressor(n_estimators=100, random_state=42),
        "decision_tree": DecisionTreeRegressor(random_state=42),
    }
    models = classifiers if task_type == "classification" else regressors

    if name == "auto":
        return models.get("random_forest")
    return models.get(name, models.get("random_forest"))


def _model_key(display_name: str, task_type: str) -> str:
    """Convert display name to model key."""
    mapping = {
        "Logistic Regression": "logistic",
        "Linear Regression": "linear",
        "Random Forest": "random_forest",
        "Gradient Boosting": "gradient_boosting",
        "Decision Tree": "decision_tree",
    }
    return mapping.get(display_name, "random_forest")
