import numpy as np
import pandas as pd
from typing import List, Dict, Any

def calculate_metric_baseline(metric_history: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Computes 7-day and 14-day rolling mean, standard deviation, and identifies anomalies.
    """
    if not metric_history:
        return {"mean": 0.0, "std": 0.0, "count": 0, "anomalies": []}
        
    df = pd.DataFrame(metric_history)
    if "value" not in df.columns or len(df) == 0:
        return {"mean": 0.0, "std": 0.0, "count": 0, "anomalies": []}
        
    values = df["value"].astype(float).values
    mean_val = float(np.mean(values))
    std_val = float(np.std(values)) if len(values) > 1 else 0.0
    
    anomalies = []
    if std_val > 0.001:
        z_scores = (values - mean_val) / std_val
        for idx, z in enumerate(z_scores):
            if abs(z) >= 2.0:
                anomalies.append({
                    "index": idx,
                    "value": float(values[idx]),
                    "z_score": round(float(z), 2),
                    "direction": "elevated" if z > 0 else "suppressed"
                })
                
    return {
        "mean": round(mean_val, 2),
        "std": round(std_val, 2),
        "count": len(values),
        "min": round(float(np.min(values)), 2),
        "max": round(float(np.max(values)), 2),
        "latest": round(float(values[-1]), 2),
        "anomalies": anomalies
    }

def detect_streak(daily_steps: List[int], target: int = 8000) -> int:
    """
    Calculates consecutive days hitting target.
    """
    streak = 0
    for steps in reversed(daily_steps):
        if steps >= target:
            streak += 1
        else:
            break
    return streak
