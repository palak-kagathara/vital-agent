import datetime
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Metric, User, HealthScore
from app.schemas import MetricCreate, MetricOut
from app.services.parser_service import parse_generic_health_csv
from app.scoring.engine import compute_overall_health_score
from app.scoring.service import refresh_user_health_score

router = APIRouter(prefix="/metrics", tags=["Metrics & Wearables"])

@router.post("/manual", response_model=MetricOut)
def log_manual_metric(payload: MetricCreate, user_id: int = 1, db: Session = Depends(get_db)):
    metric = Metric(
        user_id=user_id,
        metric_type=payload.metric_type,
        value=payload.value,
        unit=payload.unit,
        timestamp=payload.timestamp or datetime.datetime.utcnow(),
        source=payload.source
    )
    db.add(metric)
    db.commit()
    db.refresh(metric)
    
    # Recalculate health score immediately
    refresh_user_health_score(user_id, db)
    return metric

@router.post("/upload-csv")
async def upload_metrics_csv(file: UploadFile = File(...), user_id: int = 1, db: Session = Depends(get_db)):
    content = await file.read()
    csv_text = content.decode("utf-8", errors="ignore")
    parsed_metrics = parse_generic_health_csv(csv_text)
    
    if not parsed_metrics:
        raise HTTPException(status_code=400, detail="Could not parse any valid metrics from the CSV file.")
        
    created_count = 0
    for m in parsed_metrics:
        db.add(Metric(
            user_id=user_id,
            metric_type=m["metric_type"],
            value=m["value"],
            unit=m["unit"],
            timestamp=m["timestamp"],
            source=m.get("source", "csv_import")
        ))
        created_count += 1
        
    db.commit()
    refresh_user_health_score(user_id, db)
    return {"status": "success", "imported_records": created_count, "filename": file.filename}

@router.post("/sync-wearable")
def sync_wearable_data(source: str = "google_health_connect", user_id: int = 1, db: Session = Depends(get_db)):
    """
    Simulates direct native device sync (Google Health Connect or Apple HealthKit) for $0 zero aggregator cost.
    """
    now = datetime.datetime.utcnow()
    synced = [
        Metric(user_id=user_id, metric_type="steps", value=8950.0, unit="count", timestamp=now, source=source),
        Metric(user_id=user_id, metric_type="active_minutes", value=42.0, unit="minutes", timestamp=now, source=source),
        Metric(user_id=user_id, metric_type="resting_hr", value=63.0, unit="bpm", timestamp=now, source=source),
        Metric(user_id=user_id, metric_type="hrv", value=54.0, unit="ms", timestamp=now, source=source),
        Metric(user_id=user_id, metric_type="sleep_hours", value=7.4, unit="hours", timestamp=now, source=source),
    ]
    for s in synced:
        db.add(s)
    db.commit()
    refresh_user_health_score(user_id, db)
    return {"status": "success", "source": source, "synced_records": len(synced), "last_sync": str(now)}

@router.get("/history")
def get_metric_history(metric_type: str = "steps", days: int = 14, user_id: int = 1, db: Session = Depends(get_db)):
    cutoff = datetime.datetime.utcnow() - datetime.timedelta(days=days)
    records = db.query(Metric).filter(
        Metric.user_id == user_id,
        Metric.metric_type == metric_type,
        Metric.timestamp >= cutoff
    ).order_by(Metric.timestamp.asc()).all()
    
    return [{"timestamp": str(r.timestamp), "value": r.value, "unit": r.unit, "source": r.source} for r in records]
