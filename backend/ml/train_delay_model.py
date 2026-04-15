"""Train delay prediction pipeline for OPTI_PRAVAH.

Trains an XGBoost regressor (falls back to RandomForest) on the synthetic
historical_delay_training.csv dataset, using all available features including
weather severity, congestion, maintenance, previous delay, speed, route length,
and train type. Saves the pipeline to `backend/data/model/delay_model.pkl`.

Run as script: `python backend/ml/train_delay_model.py`
"""
from __future__ import annotations

import os
import sys
from typing import List

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import joblib
import numpy as np
import pandas as pd

from backend.ml.hybrid_engine import HybridMLEngine

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

DATA_DIR = os.path.join("backend", "data", "raw")
INPUT_CSV = os.path.join(DATA_DIR, "historical_delay_training.csv")
MODEL_DIR = os.path.join("backend", "data", "model")
MODEL_PATH = os.path.join(MODEL_DIR, "delay_model.pkl")

def _ensure_model_dir():
    os.makedirs(MODEL_DIR, exist_ok=True)

def _weather_to_score(w: str) -> float:
    if pd.isna(w):
        return 0.0
    w = str(w).lower()
    mapping = {
        "clear": 0.0,
        "heat": 0.2,
        "fog": 0.4,
        "rain": 0.6,
        "heavy_rain": 0.8,
        "snow": 0.8,
        "storm": 0.9,
    }
    return float(mapping.get(w, 0.0))

def _train_type_score(train_id: str) -> float:
    """Map train_id to a numeric priority/type score that the model can learn."""
    mapping = {
        "T12289": 5.0,   # Duronto — highest priority
        "T12139": 3.0,   # Superfast
        "T12105": 3.0,   # Superfast
        "T12135": 3.0,   # Superfast
        "T11039": 2.0,   # Mail
        "T17014": 2.0,   # Express
        "T90001": 1.0,   # Freight — lowest priority
    }
    return mapping.get(str(train_id), 3.0)

def _load_data(path: str) -> pd.DataFrame:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Input CSV not found: {path} - Please generate the datasets first.")
    df = pd.read_csv(path)
    print(f"Loaded training data from: {path}")
    return df

def _select_columns(df: pd.DataFrame):
    """Engineer features that align with the deterministic delay formula."""
    X = pd.DataFrame(index=df.index)
    
    # Core features from the dataset
    X["congestion_level"] = df["congestion_level"].fillna(0.0)
    X["weather"] = df["weather"].apply(_weather_to_score)
    X["previous_delay"] = df["previous_delay"].fillna(0.0)
    X["conflict_detected"] = df["maintenance_flag"].fillna(0).astype(int)
    
    # Use actual speed and route_length from the dataset if available,
    # otherwise generate realistic values
    if "speed" in df.columns:
        X["speed"] = df["speed"].fillna(90.0)
    else:
        np.random.seed(42)
        X["speed"] = np.random.normal(90, 15, len(df)).clip(40, 140).round(1)
    
    if "route_length" in df.columns:
        X["route_length"] = df["route_length"].fillna(100.0)
    else:
        np.random.seed(42)
        X["route_length"] = np.random.uniform(50, 250, len(df)).round(1)
    
    # Train type priority score — captures the train-specific delay behaviour
    if "train_id" in df.columns:
        X["train_priority"] = df["train_id"].apply(_train_type_score)
    else:
        X["train_priority"] = 3.0
    
    # Engineered interaction: weather × congestion amplification
    X["weather_congestion_interact"] = X["weather"] * X["congestion_level"]
    
    y = df["delay_minutes"].fillna(0.0).astype(float)
    return X, y

def build_and_train(X: pd.DataFrame, y: pd.Series):
    # All features are now numeric — no need for OHE on conflict_detected
    numeric_features = [
        "speed", "congestion_level", "weather", "route_length",
        "previous_delay", "conflict_detected", "train_priority",
        "weather_congestion_interact"
    ]

    numeric_transformer = Pipeline(steps=[
        ("scaler", StandardScaler()),
    ])

    preprocessor = ColumnTransformer(transformers=[
        ("num", numeric_transformer, numeric_features),
    ], remainder="drop")

    try:
        from xgboost import XGBRegressor
        model = XGBRegressor(
            n_estimators=400,
            max_depth=6,
            learning_rate=0.08,
            subsample=0.85,
            colsample_bytree=0.9,
            reg_alpha=0.1,
            reg_lambda=1.0,
            random_state=42,
            verbosity=0,
        )
        print("Using XGBoost XGBRegressor for training")
    except Exception:
        print("xgboost not available, falling back to RandomForestRegressor")
        model = RandomForestRegressor(
            n_estimators=400,
            max_depth=12,
            min_samples_leaf=5,
            random_state=42,
        )

    pipeline = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("model", model),
    ])

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    pipeline.fit(X_train, y_train)
    preds = pipeline.predict(X_test)

    mae  = mean_absolute_error(y_test, preds)
    rmse = np.sqrt(mean_squared_error(y_test, preds))
    r2   = r2_score(y_test, preds)
    
    print(f"\n{'='*50}")
    print(f"  TRAINING RESULTS")
    print(f"{'='*50}")
    print(f"  Train samples : {X_train.shape[0]}")
    print(f"  Test samples  : {X_test.shape[0]}")
    print(f"  Features used : {list(X.columns)}")
    print(f"{'='*50}")
    print(f"  R2 Score      : {r2:.4f}  {'[PASS]' if r2 > 0.80 else '[BELOW TARGET]'}")
    print(f"  MAE           : {mae:.4f} min")
    print(f"  RMSE          : {rmse:.4f} min")
    print(f"{'='*50}")

    # Per-scenario accuracy (weather-based)
    print(f"\n{'='*50}")
    print(f"  PER-SCENARIO ACCURACY")
    print(f"{'='*50}")
    
    X_test_reset = X_test.reset_index(drop=True)
    y_test_reset = y_test.reset_index(drop=True)
    preds_series = pd.Series(preds, index=X_test_reset.index)
    
    weather_labels = {0.0: "Clear", 0.2: "Heat", 0.4: "Fog", 0.6: "Rain", 0.8: "Heavy Rain", 0.9: "Storm"}
    
    for severity, label in sorted(weather_labels.items()):
        mask = X_test_reset["weather"] == severity
        if mask.sum() == 0:
            continue
        sc_r2  = r2_score(y_test_reset[mask], preds_series[mask])
        sc_mae = mean_absolute_error(y_test_reset[mask], preds_series[mask])
        status = "[PASS]" if sc_r2 > 0.80 else "[WARN]"
        print(f"  {status} {label:12s}  R2={sc_r2:.4f}  MAE={sc_mae:.2f} min  (n={mask.sum()})")
    
    # Maintenance vs no-maintenance
    for maint_val, maint_label in [(0, "No Maintenance"), (1, "Maintenance")]:
        mask = X_test_reset["conflict_detected"] == maint_val
        if mask.sum() == 0:
            continue
        sc_r2  = r2_score(y_test_reset[mask], preds_series[mask])
        sc_mae = mean_absolute_error(y_test_reset[mask], preds_series[mask])
        status = "[PASS]" if sc_r2 > 0.80 else "[WARN]"
        print(f"  {status} {maint_label:12s}  R2={sc_r2:.4f}  MAE={sc_mae:.2f} min  (n={mask.sum()})")
    
    print(f"{'='*50}")

    _ensure_model_dir()
    joblib.dump(pipeline, MODEL_PATH)
    print(f"\nSaved Pipeline Model to: {MODEL_PATH}")
    return pipeline


def main():
    df = _load_data(INPUT_CSV)
    X, y = _select_columns(df)
    pipeline = build_and_train(X, y)

if __name__ == "__main__":
    main()
