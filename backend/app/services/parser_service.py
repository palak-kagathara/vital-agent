import csv
import io
import json
import datetime
from typing import List, Dict, Any

def parse_generic_health_csv(csv_text: str) -> List[Dict[str, Any]]:
    """
    Parses CSV files exported from Google Fit, Apple Health, Whoop, or manual logs.
    Expects columns like: date/timestamp, metric_type or (steps, sleep_hours, resting_hr, etc.)
    """
    reader = csv.DictReader(io.StringIO(csv_text.strip()))
    parsed_metrics = []
    
    for row in reader:
        # Normalize keys to lowercase
        norm_row = {k.strip().lower(): v.strip() for k, v in row.items() if k and v}
        
        # Timestamp detection
        ts = None
        for date_key in ["timestamp", "date", "datetime", "day"]:
            if date_key in norm_row:
                try:
                    ts = datetime.datetime.fromisoformat(norm_row[date_key])
                except Exception:
                    try:
                        ts = datetime.datetime.strptime(norm_row[date_key], "%Y-%m-%d")
                    except Exception:
                        pass
                break
        if not ts:
            ts = datetime.datetime.utcnow()
            
        # Check if row is in columnar format (steps, sleep, hr, etc.)
        metric_mappings = {
            "steps": ("steps", "count"),
            "step_count": ("steps", "count"),
            "sleep_hours": ("sleep_hours", "hours"),
            "sleep": ("sleep_hours", "hours"),
            "resting_hr": ("resting_hr", "bpm"),
            "rhr": ("resting_hr", "bpm"),
            "heart_rate": ("resting_hr", "bpm"),
            "hrv": ("hrv", "ms"),
            "active_minutes": ("active_minutes", "minutes"),
            "calories": ("calories", "kcal"),
            "water_ml": ("water_ml", "ml"),
            "stress_level": ("stress_level", "index_10"),
            "weight": ("weight", "kg"),
            "weight_kg": ("weight", "kg")
        }
        
        found_any = False
        for col_name, (m_type, unit) in metric_mappings.items():
            if col_name in norm_row:
                try:
                    val = float(norm_row[col_name])
                    parsed_metrics.append({
                        "metric_type": m_type,
                        "value": val,
                        "unit": unit,
                        "timestamp": ts,
                        "source": "csv_import"
                    })
                    found_any = True
                except ValueError:
                    continue
                    
        # Or row-based format: (metric_type, value, unit)
        if not found_any and "metric_type" in norm_row and "value" in norm_row:
            try:
                parsed_metrics.append({
                    "metric_type": norm_row["metric_type"],
                    "value": float(norm_row["value"]),
                    "unit": norm_row.get("unit", "units"),
                    "timestamp": ts,
                    "source": "csv_import"
                })
            except ValueError:
                pass
                
    return parsed_metrics

def parse_health_connect_json(json_text: str) -> List[Dict[str, Any]]:
    """
    Parses Google Health Connect JSON export payload.
    """
    try:
        data = json.loads(json_text)
        metrics = []
        records = data.get("records", data if isinstance(data, list) else [])
        for r in records:
            m_type = r.get("type", r.get("metric_type", "steps"))
            val = float(r.get("value", r.get("count", 0)))
            unit = r.get("unit", "units")
            ts_str = r.get("startTime", r.get("timestamp", datetime.datetime.utcnow().isoformat()))
            try:
                ts = datetime.datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
            except Exception:
                ts = datetime.datetime.utcnow()
                
            metrics.append({
                "metric_type": m_type,
                "value": val,
                "unit": unit,
                "timestamp": ts,
                "source": "google_health_connect"
            })
        return metrics
    except Exception:
        return []
