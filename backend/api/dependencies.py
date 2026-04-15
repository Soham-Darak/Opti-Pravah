import os
import joblib
from backend.routing.graph_builder import build_graph

# Shared persistent resources to prevent repetitive physical I/O overhead on APIs
_GRAPH = None
_MODEL = None
_TRAIN_SERIES = {}

MODEL_PATH = os.path.join("backend", "data", "model", "delay_model.pkl")

def get_graph():
    global _GRAPH
    if _GRAPH is None:
        print("Lazy Loading NetworkX Graph into RAM...")
        _GRAPH = build_graph()
    return _GRAPH

def get_model():
    global _MODEL
    if _MODEL is None:
        print("Initializing new HybridMLEngine into RAM...")
        from backend.ml.hybrid_engine import HybridMLEngine
        _MODEL = HybridMLEngine()
    return _MODEL
    
def get_train_series():
    global _TRAIN_SERIES
    return _TRAIN_SERIES
