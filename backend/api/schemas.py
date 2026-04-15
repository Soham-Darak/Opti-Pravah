from pydantic import BaseModel
from typing import Optional, List, Dict

class TrainRequest(BaseModel):
    train_id: str
    source: str
    destination: str
    speed: float
    congestion_level: float
    weather: str
    previous_delay: float
    conflict_detected: int
    route_length: float
    blocked_block_id: Optional[str] = None

class ModelInfo(BaseModel):
    name: str
    algorithm: str
    accuracy: str

class DelayResponse(BaseModel):
    predicted_delay: float
    volatility: float = 0.0
    lstm_trend: float = 0.0
    lstm_confidence: int = 0
    confidence: int = 90
    feature_importance: dict = {}
    model_source: str = "in-memory"
    model_info: Optional[ModelInfo] = None

class RerouteRequest(BaseModel):
    train_id: str
    source: str
    destination: str
    speed: float
    congestion_level: float
    weather: str
    previous_delay: float
    conflict_detected: int
    route_length: float
    blocked_block_id: Optional[str] = None
    scenario: Optional[str] = "NORMAL"

class SegmentDetail(BaseModel):
    from_station: str
    to_station: str
    time_min: float
    distance_km: float

class RerouteResponse(BaseModel):
    rerouted: bool
    predicted_delay: Optional[float] = None
    new_path: Optional[List[str]] = None
    old_path: Optional[List[str]] = None
    total_time_min: Optional[float] = None
    original_time_min: Optional[float] = None
    time_saved_min: Optional[float] = None
    delay_added_min: Optional[float] = None
    mandatory_stations: Optional[List[str]] = None
    mandatory_preserved: Optional[bool] = None
    skipped_stations: Optional[List[str]] = None
    collision_free: Optional[bool] = None
    segments: Optional[List[SegmentDetail]] = None
    feasibility_score: Optional[float] = None
    error: Optional[str] = None
    deviation_score: Optional[float] = None
    avoided_blocks: Optional[List[str]] = None
    reroute_reason: Optional[str] = None
    detailed_old_path: Optional[List[str]] = None
    detailed_new_path: Optional[List[str]] = None
