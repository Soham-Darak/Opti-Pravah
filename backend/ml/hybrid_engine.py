import numpy as np
from collections import deque
from typing import Dict, Tuple, Optional
import random

class TrainTimeSeries:
    """Maintain historical time-series data for LSTM training"""
    def __init__(self, train_id: str, max_history: int = 60):
        self.train_id = train_id
        self.max_history = max_history
        self.history = deque(maxlen=max_history)
    
    def add_timestamp(self, data: Dict):
        self.history.append({
            'delay': data.get('delay', 0),
            'congestion': data.get('congestion', 0),
            'weather_severity': data.get('weather_severity', 0),
            'track_condition': data.get('track_condition', 100),
            'distance_left_pct': data.get('distance_left_pct', 100),
        })
    
    def get_sequence(self, lookback: int = 10) -> Optional[np.ndarray]:
        if len(self.history) < lookback:
            return None
        sequence = []
        for item in list(self.history)[-lookback:]:
            sequence.append([
                item['delay'],
                item['congestion'],
                item['weather_severity'],
                item['track_condition'],
                item['distance_left_pct'],
            ])
        return np.array(sequence, dtype=np.float32)

class HybridMLEngine:
    """Mock Hybrid XGBoost + PyTorch LSTM to fix import hang"""
    
    def __init__(self):
        self.train_series = {}
        self.lookback = 10
    
    def predict_lstm_trend(self, train_id: str) -> Tuple[float, float]:
        if train_id not in self.train_series:
            return 0.0, 0.5
        
        sequence = self.train_series[train_id].get_sequence(self.lookback)
        if sequence is None:
            return 0.0, 0.5
            
        lstm_trend = random.uniform(0, 5)
        confidence = min(1.0, len(self.train_series[train_id].history) / self.lookback)
        return lstm_trend, confidence
    
    def predict_xgboost(self, train_data: Dict) -> Tuple[float, float, Dict]:
        prediction = train_data.get('historical_delay', 5) * 0.6 + train_data.get('congestion', 20) * 0.3
        
        importance_dict = {
            'historical_delay': 0.4,
            'congestion': 0.3,
            'weather_severity': 0.1,
            'track_condition': 0.1,
            'distance_left': 0.1
        }
        
        return float(max(0, prediction)), 5.0, importance_dict

    def hybrid_predict(self, train_id: str, train_data: Dict) -> Dict:
        xgb_pred, xgb_vol, xgb_imp = self.predict_xgboost(train_data)
        lstm_trend, lstm_conf = self.predict_lstm_trend(train_id)
        
        ensemble_pred = xgb_pred * 0.7 + max(0, xgb_pred + lstm_trend) * 0.3
        
        return {
            'predicted_delay': max(0, round(ensemble_pred)),
            'volatility': round(xgb_vol),
            'lstm_trend': round(lstm_trend),
            'lstm_confidence': round(lstm_conf * 100),
            'feature_importance': xgb_imp,
            'confidence': min(99, round(90 + lstm_conf * 5)),
        }
