"""Graph builder for OPTI_PRAVAH routing.

Reads `data/raw/track_blocks.csv`, `track_segments.csv` and constructs NetworkX directed graphs
where stations or platforms are nodes and blocks/tracks are directed edges with attributes.

Function
- build_graph(track_blocks_csv: str | None) -> dict
"""
from __future__ import annotations

import csv
import os
from datetime import datetime
from typing import Optional, Dict

try:
    import networkx as nx
except Exception as exc:  # pragma: no cover - meaningful error if dependency missing
    raise RuntimeError("networkx is required by graph_builder.py: install with 'pip install networkx'") from exc


def _default_track_blocks_path() -> str:
    # Relative path from this file to data/raw/track_blocks.csv
    base = os.path.dirname(__file__)
    return os.path.normpath(os.path.join(base, "..", "data", "raw", "track_blocks.csv"))

def _default_track_segments_path() -> str:
    base = os.path.dirname(__file__)
    return os.path.normpath(os.path.join(base, "..", "data", "raw", "track_segments.csv"))

def _get_active_maintenance_blocks() -> set:
    base = os.path.dirname(__file__)
    maintenance_path = os.path.normpath(os.path.join(base, "..", "data", "raw", "maintenance_windows.csv"))
    if not os.path.exists(maintenance_path):
        return set()
    current_hour = datetime.now().hour
    active = set()
    try:
        with open(maintenance_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                sh = int(row['start_hour'])
                eh = int(row['end_hour'])
                if sh <= current_hour <= eh or (sh > eh and (current_hour >= sh or current_hour <= eh)):
                    active.add(row['section'])
    except Exception:
        pass
    return active


def _parse_int(value: str, default: int = 0) -> int:
    try:
        if not value: return default
        return int(float(value))
    except Exception:
        return default


def _parse_float(value: str, default: float = 0.0) -> float:
    try:
        if not value: return default
        return float(value)
    except Exception:
        return default


def build_graph(track_blocks_csv: Optional[str] = None) -> Dict[str, "nx.DiGraph"]:
    """Builds and returns both the station-level and track-level NetworkX DiGraphs.

    Returns:
        dict: {"station_graph": G, "track_graph": TG}
    """
    if track_blocks_csv is None:
        track_blocks_csv = _default_track_blocks_path()
        
    track_segments_csv = _default_track_segments_path()

    G = nx.DiGraph()
    TG = nx.DiGraph()
    
    active_maintenance = _get_active_maintenance_blocks()

    if os.path.exists(track_blocks_csv):
        with open(track_blocks_csv, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                # accept multiple schema variants: support both 'block_id' and 'track_block_id'
                block_id = row.get("block_id") or row.get("track_block_id")
                u = row.get("from_station")
                v = row.get("to_station")
                if not (block_id and u and v):
                    continue

                # normalize numeric attributes
                distance = _parse_float(row.get("distance_km") or row.get("length_km") or row.get("distance"))
                max_speed = _parse_int(row.get("max_speed") or row.get("max_speed_kmh"))
                headway = _parse_int(row.get("headway_min") or row.get("headway"))
                capacity = _parse_int(row.get("capacity") or row.get("capacity_tph"))
                line_type = row.get("line_type") or row.get("line") or "main"
                alternate = row.get("alternate")
                # normalize alternate to int 0/1
                try:
                    alternate = int(float(alternate)) if alternate is not None and alternate != "" else 0
                except Exception:
                    alternate = 1 if str(alternate).strip().lower() in ("true", "yes", "y") else 0

                section = f"{u}-{v}"
                rev_section = f"{v}-{u}"
                blocked = section in active_maintenance or rev_section in active_maintenance

                # add nodes and directed edge
                G.add_node(u)
                G.add_node(v)
                G.add_edge(u, v, block_id=block_id, distance_km=distance, max_speed=max_speed,
                           headway_min=headway, capacity=capacity, line_type=line_type, alternate=alternate, blocked=blocked)

    if os.path.exists(track_segments_csv):
        with open(track_segments_csv, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                track_id = row.get("track_id")
                block_id = row.get("block_id")
                from_st = row.get("from_station")
                to_st = row.get("to_station")
                from_pf = row.get("from_platform")
                to_pf = row.get("to_platform")
                current_status = row.get("current_status", "active")
                is_bidir_str = row.get("is_bidirectional", "false").lower()
                is_bidirectional = is_bidir_str in ("true", "1", "yes")

                if not (track_id and from_st and to_st and from_pf and to_pf):
                    continue
                
                u_node = f"{from_st}:{from_pf}"
                v_node = f"{to_st}:{to_pf}"

                distance = _parse_float(row.get("distance_km"))
                max_speed = _parse_int(row.get("max_speed_kmh"))

                section = f"{from_st}-{to_st}"
                rev_section = f"{to_st}-{from_st}"
                maint_blocked = section in active_maintenance or rev_section in active_maintenance
                
                blocked = maint_blocked or current_status != "active"

                TG.add_node(u_node)
                TG.add_node(v_node)
                
                edge_attrs = {
                    "track_id": track_id,
                    "block_id": block_id,
                    "track_type": row.get("track_type"),
                    "max_speed_kmh": max_speed,
                    "distance_km": distance,
                    "is_bidirectional": is_bidirectional,
                    "parallel_track_id": row.get("parallel_track_id"),
                    "current_status": current_status,
                    "blocked": blocked
                }
                
                TG.add_edge(u_node, v_node, **edge_attrs)
                if is_bidirectional:
                    TG.add_edge(v_node, u_node, **edge_attrs)

    return {"station_graph": G, "track_graph": TG}


__all__ = ["build_graph"]
