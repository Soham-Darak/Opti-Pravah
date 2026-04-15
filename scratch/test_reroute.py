import requests

def test_reroute():
    payload = {
        "train_id": "T12139",
        "source": "BSL",
        "destination": "CSMT",
        "speed": 80.0,
        "congestion_level": 0.8,
        "weather": "storm",
        "previous_delay": 15.0,
        "conflict_detected": 1,
        "route_length": 120.0
    }
    
    try:
        response = requests.post("http://localhost:8000/auto-reroute", json=payload)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_reroute()
