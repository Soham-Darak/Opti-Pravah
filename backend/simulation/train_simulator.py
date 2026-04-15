"""Train simulator for OPTI_PRAVAH.

Simulates multiple trains moving on the railway graph built from
`data/raw/track_blocks.csv`.

Features:
- loads graph via `build_graph()`
- initializes trains with id, current_station, destination_station, speed_kmh, delay_minutes
- computes shortest path using `shortest_path()`
- steps through time (1-minute timesteps) moving trains along path
- maintains `occupied_blocks` per train and uses `check_collision()` before movement
- increases delay when collisions are detected
- logs every timestep to a pandas DataFrame and returns it

This module can be used programmatically or run as a quick demo.
"""
from __future__ import annotations

import math
import random
from typing import Dict, List, Optional

import pandas as pd

import sys
import os

# Robust imports: allow running this file as a script or as a package
try:
    from ..routing.graph_builder import build_graph
    from ..routing.path_finder import shortest_path
    from ..routing.collision_checker import check_collision
except Exception:
    # when executed as a script, add project root to sys.path
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    from backend.routing.graph_builder import build_graph
    from backend.routing.path_finder import shortest_path
    from backend.routing.collision_checker import check_collision


class Train:
    def __init__(self, train_id: str, current_station: str, destination_station: str,
                 speed_kmh: float = 80.0, delay_minutes: int = 0):
        self.train_id = train_id
        self.current_station = current_station
        self.destination_station = destination_station
        self.speed_kmh = float(speed_kmh)
        self.delay_minutes = int(delay_minutes)
        self.path: List[str] = []  # station nodes
        self.next_index: int = 0  # index in path for next station to go to
        self.status: str = "idle"  # idle, moving, delayed, arrived
        self.occupied_blocks: List[str] = []
        self.remaining_travel_min: int = 0

    def at_destination(self) -> bool:
        return self.current_station == self.destination_station


def _get_block_id(graph, u: str, v: str) -> Optional[str]:
    if graph.has_edge(u, v):
        return graph[u][v].get("block_id")
    return None


def _travel_time_min(distance_km: float, speed_kmh: float) -> int:
    if speed_kmh <= 0 or distance_km <= 0:
        return max(1, int(math.ceil(distance_km * 60)))
    minutes = distance_km / speed_kmh * 60.0
    return max(1, int(math.ceil(minutes)))


def run_simulation(trains_spec: List[Dict], max_timesteps: int = 240) -> pd.DataFrame:
    """Run the simulation and return a pandas DataFrame log.

    Args:
        trains_spec: list of dicts with keys: train_id, current_station, destination_station, speed_kmh (optional), delay_minutes (optional)
        max_timesteps: maximum timesteps (minutes) to simulate
    """
    graph = build_graph()

    # initialize Train objects
    trains: List[Train] = []
    for spec in trains_spec:
        t = Train(train_id=spec["train_id"],
                  current_station=spec["current_station"],
                  destination_station=spec["destination_station"],
                  speed_kmh=spec.get("speed_kmh", 80.0),
                  delay_minutes=spec.get("delay_minutes", 0))
        # compute path
        path = shortest_path(graph, t.current_station, t.destination_station)
        t.path = path if path is not None else []
        t.next_index = 1 if len(t.path) > 1 else 0
        if t.at_destination():
            t.status = "arrived"
        trains.append(t)

    logs: List[Dict] = []

    for timestep in range(max_timesteps):
        # build occupancy map for collision checking
        occupancy_map: Dict[str, List[str]] = {}
        for tr in trains:
            occupancy_map[tr.train_id] = list(tr.occupied_blocks)

        for tr in trains:
            # log current state before actions
            logs.append({
                "timestep": timestep,
                "train_id": tr.train_id,
                "station": tr.current_station,
                "delay": tr.delay_minutes,
                "status": tr.status,
            })

        # process movement decisions after logging
        for tr in trains:
            if tr.status == "arrived":
                continue

            if tr.delay_minutes > 0:
                # still delayed; decrement and continue
                tr.delay_minutes = max(0, tr.delay_minutes - 1)
                if tr.delay_minutes == 0 and not tr.at_destination():
                    tr.status = "idle"
                else:
                    tr.status = "delayed"
                continue

            if tr.status == "moving":
                # decrement remaining travel
                tr.remaining_travel_min = max(0, tr.remaining_travel_min - 1)
                if tr.remaining_travel_min == 0:
                    # arrive at next station
                    # retrieve the target station from path
                    if tr.next_index < len(tr.path):
                        arrived_station = tr.path[tr.next_index]
                        tr.current_station = arrived_station
                        # free occupied blocks
                        tr.occupied_blocks = []
                        tr.next_index += 1
                        if tr.at_destination() or tr.next_index >= len(tr.path):
                            tr.status = "arrived"
                        else:
                            tr.status = "idle"
                    else:
                        tr.status = "arrived"
                continue

            # tr.status is idle (or other) and not delayed or moving
            if tr.at_destination():
                tr.status = "arrived"
                continue

            # attempt to start next movement
            if tr.next_index >= len(tr.path):
                tr.status = "arrived"
                continue

            u = tr.current_station
            v = tr.path[tr.next_index]
            block_id = _get_block_id(graph, u, v)
            if block_id is None:
                # no direct block, cannot proceed -> mark delayed
                tr.delay_minutes += 2
                tr.status = "delayed"
                continue

            # collision check
            # existing occupancies exclude this train itself
            existing = {tid: occ for tid, occ in occupancy_map.items() if tid != tr.train_id}
            collision_found, collisions = check_collision(existing, [block_id])
            if collision_found:
                # increase delay and do not start movement
                tr.delay_minutes += 3  # penalize with a few minutes
                tr.status = "delayed"
                continue

            # start movement
            distance = float(graph[u][v].get("distance_km", 1.0))
            travel_min = _travel_time_min(distance, tr.speed_kmh)
            tr.remaining_travel_min = travel_min
            tr.status = "moving"
            tr.occupied_blocks = [block_id]

        # if all trains arrived early, break
        if all(t.status == "arrived" for t in trains):
            break

    df = pd.DataFrame(logs)
    return df


def _demo():
    # demo usage: build graph, pick random stations and run a short sim
    G = build_graph()
    nodes = list(G.nodes())
    if len(nodes) < 2:
        print("Not enough stations in graph to demo simulation.")
        return
    # create few trains with random source/destination
    specs = []
    for i in range(6):
        s = random.choice(nodes)
        d = random.choice(nodes)
        while d == s:
            d = random.choice(nodes)
        specs.append({
            "train_id": f"SIM{i+1}",
            "current_station": s,
            "destination_station": d,
            "speed_kmh": random.choice([60, 80, 100, 120]),
            "delay_minutes": 0,
        })

    df = run_simulation(specs, max_timesteps=180)
    print(df.head(20))


if __name__ == "__main__":
    _demo()
