import pandas as pd
import networkx as nx
import os
import sys

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.routing.graph_builder import build_graph

print("Loading Physical Network Nodes...")
graph_dict = build_graph()
G = graph_dict.get("station_graph", graph_dict)
trains_path = os.path.join("backend", "data", "raw", "trains.csv")
trains = pd.read_csv(trains_path)

schedules = []
for idx, row in trains.iterrows():
    tid = row["train_id"]
    src = row["source"]
    dst = row["destination"]
    speed = float(row.get("max_speed", 80))
    
    if src not in G or dst not in G: 
        continue
        
    try:
        path = nx.shortest_path(G, src, dst, weight="distance_km")
    except nx.NetworkXNoPath:
        continue
        
    current_time = 480 
    
    schedules.append({
        "train_id": tid, 
        "station_code": path[0],
        "arrival_min": current_time, 
        "departure_min": current_time + 10, 
        "day": 1
    })
    
    for i in range(len(path)-1):
        u = path[i]
        v = path[i+1]
        dist = G.edges[u,v].get("distance_km", 50)
        time_mins = int((float(dist) / speed) * 60)
        
        current_time += time_mins
        arr = current_time
        dep = current_time + 5 
        schedules.append({
            "train_id": tid, 
            "station_code": v,
            "arrival_min": arr, 
            "departure_min": dep, 
            "day": 1
        })
        current_time = dep

out_df = pd.DataFrame(schedules)
out_path = os.path.join("backend", "data", "raw", "schedules.csv")
out_df.to_csv(out_path, index=False)
print(f"Generated {len(out_df)} schedule waypoints safely matching the physics engine natively.")
