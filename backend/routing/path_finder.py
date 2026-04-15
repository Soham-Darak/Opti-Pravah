"""Path finding helpers for OPTI_PRAVAH routing.

Provides shortest_path, path_distance and track_level path finding utilities.
"""
from __future__ import annotations

from typing import List, Optional, Tuple

try:
    import networkx as nx
except Exception as exc:
    raise RuntimeError("networkx is required by path_finder.py: install with 'pip install networkx'") from exc


def shortest_path(graph: "nx.Graph", source: str, destination: str) -> Optional[List[str]]:
    """Return the shortest path (list of station codes) by distance_km.

    Returns None when no path exists.
    """
    if source not in graph or destination not in graph:
        return None
    try:
        path = nx.shortest_path(graph, source=source, target=destination, weight="distance_km")
        return path
    except nx.NetworkXNoPath:
        return None


def path_distance(graph: "nx.Graph", path: List[str]) -> float:
    """Compute the total distance_km for a given path (list of nodes).

    Raises ValueError if an edge in the path is missing.
    """
    if not path or len(path) == 1:
        return 0.0
    total = 0.0
    for u, v in zip(path[:-1], path[1:]):
        if not graph.has_edge(u, v):
            raise ValueError(f"No edge between {u} and {v}")
        total += float(graph[u][v].get("distance_km", 0.0))
    return total

def find_track_level_path(track_graph: "nx.DiGraph", from_platform_node: str, to_platform_node: str) -> Tuple[Optional[List[str]], List[str]]:
    """Find the shortest path on the track-level graph respecting blocked edges.

    Returns:
        (visited_platform_nodes, track_ids_used)
    """
    if from_platform_node not in track_graph or to_platform_node not in track_graph:
        return None, []
    
    def weight_func(u, v, d):
        if d.get("blocked"):
            return None # Ignore blocked edges
        return d.get("distance_km", 1.0)
    
    try:
        path = nx.shortest_path(track_graph, source=from_platform_node, target=to_platform_node, weight=weight_func)
    except nx.NetworkXNoPath:
        return None, []
        
    track_ids = []
    for u, v in zip(path[:-1], path[1:]):
        track_ids.append(track_graph[u][v]["track_id"])
        
    return path, track_ids

__all__ = ["shortest_path", "path_distance", "find_track_level_path"]

