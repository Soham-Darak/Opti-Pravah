"""Collision checker for OPTI_PRAVAH routing.

Provides track-level occupancy based collision detection utility.

Function:
- check_collision(train_states, candidate_route) -> (bool, dict)
- is_track_occupied(track_id) -> bool
- is_platform_available(station_id, platform_number) -> bool
"""
from __future__ import annotations

import csv
import os
from typing import Dict, Iterable, List, Tuple, Union

_OCCUPIED_TRACKS = set()
_OCCUPIED_PLATFORMS = set()
_CONNECTIONS_LOADED = False
_PLATFORM_CONNECTIONS = {}


def _load_connections():
    global _CONNECTIONS_LOADED, _PLATFORM_CONNECTIONS
    if _CONNECTIONS_LOADED:
        return
    base = os.path.dirname(__file__)
    conn_path = os.path.normpath(os.path.join(base, "..", "data", "raw", "platform_track_connections.csv"))
    if os.path.exists(conn_path):
        with open(conn_path, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                st = row.get("station_id")
                pf = row.get("platform_number")
                if st and pf:
                    _PLATFORM_CONNECTIONS[f"{st}:{pf}"] = row
    _CONNECTIONS_LOADED = True


def _normalize_train_states(train_states: Union[Dict[str, Dict], Iterable[str]]) -> Dict[str, List[str]]:
    """Normalize train_states into mapping train_id -> list(track_ids).
    Supports dict or iterable of track ids.
    """
    if isinstance(train_states, dict):
        out: Dict[str, List[str]] = {}
        for tid, info in train_states.items():
            if isinstance(info, dict) and "occupied_tracks" in info:
                out[tid] = list(info.get("occupied_tracks") or [])
            elif isinstance(info, (list, tuple, set)):
                out[tid] = list(info)
            else:
                out[tid] = [info] if info is not None else []
        return out
    else:
        return {"existing": list(train_states)}


def sync_occupancy(train_states: Union[Dict[str, Dict], Iterable[str]], occupied_platforms: Iterable[str] = None):
    """Sync internal sets for checking."""
    global _OCCUPIED_TRACKS, _OCCUPIED_PLATFORMS
    normalized = _normalize_train_states(train_states)
    
    _OCCUPIED_TRACKS.clear()
    for tracks in normalized.values():
        _OCCUPIED_TRACKS.update(tracks)
        
    _OCCUPIED_PLATFORMS.clear()
    if occupied_platforms:
        _OCCUPIED_PLATFORMS.update(occupied_platforms)


def check_collision(train_states: Union[Dict[str, Dict], Iterable[str]], candidate_route: List[str]) -> Tuple[bool, Dict[str, List[str]]]:
    """Check if any track in candidate_route is already occupied.

    Args:
        train_states: current occupancy of tracks
        candidate_route: list of track ids the candidate will occupy

    Returns:
        (collision_found, collisions)
    """
    _load_connections()
    collisions: Dict[str, List[str]] = {}
    normalized = _normalize_train_states(train_states)
    candidate_set = set(candidate_route)

    for tid, occupied in normalized.items():
        overlap = candidate_set.intersection(set(occupied))
        if overlap:
            collisions[tid] = sorted(list(overlap))

    return (len(collisions) > 0, collisions)


def is_track_occupied(track_id: str) -> bool:
    """Return True if a track is currently occupied."""
    return track_id in _OCCUPIED_TRACKS


def is_platform_available(station_id: str, platform_number: str) -> bool:
    """Return True if a platform is not occupied."""
    _load_connections()
    return f"{station_id}:{platform_number}" not in _OCCUPIED_PLATFORMS


__all__ = ["check_collision", "sync_occupancy", "is_track_occupied", "is_platform_available"]

