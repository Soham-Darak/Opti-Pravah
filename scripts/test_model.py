import os
import joblib
import pandas as pd

# Path to the trained model
MODEL_PATH = os.path.join("backend", "data", "model", "delay_model.pkl")

def test_model():
    print(f"Loading model from {MODEL_PATH}...\n")
    if not os.path.exists(MODEL_PATH):
        print("Model not found! Please run 'python backend/ml/train_delay_model.py' first.")
        return

    # Load the trained pipeline
    pipeline = joblib.load(MODEL_PATH)

    # Let's create two extreme test cases to verify the model predicts differently
    
    # Test Case 1: Ideal Conditions (Clear weather, no conflicts, fast train)
    ideal_conditions = {
        "speed": 110,
        "congestion_level": 0.2,   # Very low congestion
        "weather": 0.0,            # 0.0 = clear weather equivalent
        "conflict_detected": 0,    # No block collision
        "route_length": 50,
        "previous_delay": 0        # Completely on time
    }

    # Test Case 2: Terrible Conditions (Congestion, Heavy Rain, Ongoing Conflicts, previous delays)
    terrible_conditions = {
        "speed": 40,
        "congestion_level": 0.95,  # Extreme congestion
        "weather": 0.6,            # 0.6+ = rain equivalent
        "conflict_detected": 1,    # Collision/conflict detected ahead
        "route_length": 150,
        "previous_delay": 25       # Already running late
    }

    # Convert to DataFrame since this is what our sklearn pipeline expects
    test_df = pd.DataFrame([ideal_conditions, terrible_conditions])

    print("--- Test Scenarios ---")
    print("Scenario 1: Ideal Conditions (Clear, no traffic, fast)")
    print("Scenario 2: Terrible Conditions (Rain, highly congested, conflict detected, slow)\n")

    # Predict outputs
    predictions = pipeline.predict(test_df)

    print("--- Model Predictions ---")
    print(f"Scenario 1 Predicted Delay: {predictions[0]:.2f} minutes")
    print(f"Scenario 2 Predicted Delay: {predictions[1]:.2f} minutes\n")

    if predictions[1] > predictions[0]:
        print("SUCCESS: The model correctly predicts higher delays for worse conditions!")
    else:
        print("WARNING: The model did not predict higher delays for worse conditions. It may need retraining.")

if __name__ == "__main__":
    test_model()
