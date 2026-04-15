"""Generate simulation logs CSV using the built simulator.
Saves to data/processed/simulation_logs.csv (creates directory if needed).
"""
from __future__ import annotations
import os
import sys
import random

# make imports robust when running as script
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

try:
    from backend.routing.graph_builder import build_graph
    from backend.simulation.train_simulator import run_simulation
except Exception as e:
    # fallback to package-relative imports
    from ..routing.graph_builder import build_graph  # type: ignore
    from ..simulation.train_simulator import run_simulation  # type: ignore


def main():
    G = build_graph()
    nodes = list(G.nodes())
    if not nodes:
        print("No nodes in graph; run dataset generator first")
        return

    specs = []
    # create 4000 trains with varied routes
    for i in range(4000):
        s = random.choice(nodes)
        d = random.choice(nodes)
        while d == s:
            d = random.choice(nodes)
        specs.append({
            "train_id": f"TG{i+1}",
            "current_station": s,
            "destination_station": d,
            "speed_kmh": random.choice([60, 80, 100, 120]),
            "delay_minutes": 0,
        })

    df = run_simulation(specs, max_timesteps=480)
    out_dir = os.path.join("backend", "data", "processed")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "simulation_logs.csv")
    df.to_csv(out_path, index=False)
    print(f"Wrote {out_path} rows={df.shape[0]}")


if __name__ == "__main__":
    main()
