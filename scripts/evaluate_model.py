import os
import joblib
import pandas as pd
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import sys

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.ml.train_delay_model import _load_data, _select_columns

def evaluate():
    print("Loading Digital Twin Delay Dataset...")
    INPUT_CSV = os.path.join("backend", "data", "raw", "historical_delay_training.csv")
    df = _load_data(INPUT_CSV)

    print("Mapping synthetic operational physics...")
    X, y = _select_columns(df)

    print("Loading AI Model Weights...")
    model_path = os.path.join("backend", "data", "model", "delay_model.pkl")
    model = joblib.load(model_path)

    print(f"Executing batch inference across {len(X)} scenarios...\n")
    preds = model.predict(X)

    mae = mean_absolute_error(y, preds)
    rmse = np.sqrt(mean_squared_error(y, preds))
    r2 = r2_score(y, preds)

    print("="*40)
    print("      AI PERFORMANCE METRICS")
    print("="*40)
    print(f"R-Squared (R²): {r2:.4f} (Accuracy Score)")
    print(f"MAE:            {mae:.4f} Minutes")
    print(f"RMSE:           {rmse:.4f} Minutes")

    # Extract dynamic feature importances
    try:
        importances = None
        features = X.columns.tolist()
        
        # Check if it's a wrapped scikit Pipeline
        if hasattr(model, 'named_steps'):
            regressor = model.named_steps.get('model')
            if hasattr(regressor, 'feature_importances_'):
                # Extract transformed feature names
                preprocessor = model.named_steps.get('preprocessor')
                try:
                    features = preprocessor.get_feature_names_out()
                except:
                    pass
                importances = regressor.feature_importances_
        
        if importances is not None:
            print("\n="*40)
            print("   DECISION ENGINE WEIGHTS (IMPACT)")
            print("="*40)
            ranked = sorted(zip(features, importances), key=lambda x: x[1], reverse=True)
            for f, imp in ranked:
                print(f"{str(f).ljust(30)}: {imp*100:.2f}%")
    except Exception as e:
        print(f"\n[Could not extract feature importances: {e}]")

if __name__ == "__main__":
    evaluate()
