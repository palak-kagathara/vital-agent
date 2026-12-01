import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import (
    User,
    Metric,
    Meal,
    HealthScore,
    Recommendation,
    Conversation,
    Message,
    Alert,
    Reminder,
    Device,
)

router = APIRouter(prefix="/privacy", tags=["DPDP Act 2023 & Privacy"])

@router.get("/export")
def export_user_data(user_id: int = 1, db: Session = Depends(get_db)):
    """
    Compliance with India DPDP Act 2023 & GDPR: User right to data portability.
    Exports all personal health data, telemetry, and history in machine-readable JSON format.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    metrics = db.query(Metric).filter(Metric.user_id == user_id).all()
    meals = db.query(Meal).filter(Meal.user_id == user_id).all()
    scores = db.query(HealthScore).filter(HealthScore.user_id == user_id).all()
    recommendations = db.query(Recommendation).filter(Recommendation.user_id == user_id).all()
    alerts = db.query(Alert).filter(Alert.user_id == user_id).all()
    reminders = db.query(Reminder).filter(Reminder.user_id == user_id).all()
    devices = db.query(Device).filter(Device.user_id == user_id).all()
    conversations = db.query(Conversation).filter(Conversation.user_id == user_id).all()
    
    # Export conversations and message history
    conversations_export = []
    for conv in conversations:
        msgs = db.query(Message).filter(Message.conversation_id == conv.id).order_by(Message.created_at.asc()).all()
        conversations_export.append({
            "session_id": conv.id,
            "title": conv.title,
            "created_at": conv.created_at.isoformat() if conv.created_at else None,
            "messages": [
                {
                    "id": m.id,
                    "role": m.role,
                    "content": m.content,
                    "is_red_flag": m.is_red_flag,
                    "created_at": m.created_at.isoformat() if m.created_at else None,
                }
                for m in msgs
            ]
        })
    
    return {
        "export_timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "compliance": "India DPDP Act 2023 & GDPR Article 20",
        "user_profile": {
            "name": user.name,
            "email": user.email,
            "age": user.age,
            "sex": user.sex,
            "height_cm": user.height_cm,
            "weight_kg": user.weight_kg,
            "goal": user.primary_goal,
            "diet_type": user.diet_type,
            "activity_level": user.activity_level,
            "conditions": user.known_conditions,
            "allergies": user.allergies,
            "consent_data_processing": user.consent_data_processing,
            "consent_dpdp_act": user.consent_dpdp_act,
            "created_at": user.created_at.isoformat() if user.created_at else None,
        },
        "metrics_count": len(metrics),
        "metrics": [
            {
                "type": m.metric_type,
                "value": m.value,
                "unit": m.unit,
                "source": m.source,
                "timestamp": m.timestamp.isoformat() if m.timestamp else None,
            }
            for m in metrics
        ],
        "meals": [
            {
                "name": m.meal_name,
                "meal_type": m.meal_type,
                "calories": m.calories,
                "protein_g": m.protein_g,
                "carbs_g": m.carbs_g,
                "fat_g": m.fat_g,
                "fiber_g": m.fiber_g,
                "notes": m.notes,
                "time": m.timestamp.isoformat() if m.timestamp else None,
            }
            for m in meals
        ],
        "health_scores": [
            {
                "date": str(s.date),
                "overall_score": s.overall_score,
                "activity_subscore": s.activity_subscore,
                "sleep_subscore": s.sleep_subscore,
                "nutrition_subscore": s.nutrition_subscore,
                "heart_subscore": s.heart_subscore,
                "body_subscore": s.body_subscore,
                "mental_subscore": s.mental_subscore,
                "explanation": s.explanation,
                "calculated_at": s.calculated_at.isoformat() if s.calculated_at else None,
            }
            for s in scores
        ],
        "recommendations": [
            {
                "title": r.title,
                "text": r.text,
                "category": r.category,
                "reason": r.reason,
                "priority": r.priority,
                "status": r.status,
                "outcome": r.outcome,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in recommendations
        ],
        "alerts": [
            {
                "type": a.alert_type,
                "severity": a.severity,
                "title": a.title,
                "message": a.message,
                "action_taken": a.action_taken,
                "created_at": a.created_at.isoformat() if a.created_at else None,
            }
            for a in alerts
        ],
        "reminders": [
            {
                "title": rem.title,
                "type": rem.reminder_type,
                "scheduled_time": rem.scheduled_time,
                "frequency": rem.frequency,
                "is_active": rem.is_active,
                "created_at": rem.created_at.isoformat() if rem.created_at else None,
            }
            for rem in reminders
        ],
        "connected_devices": [
            {
                "source": d.source,
                "device_name": d.device_name,
                "is_connected": d.is_connected,
                "last_sync": d.last_sync.isoformat() if d.last_sync else None,
            }
            for d in devices
        ],
        "conversations": conversations_export,
    }

@router.delete("/delete-all")
def delete_all_user_data(user_id: int = 1, db: Session = Depends(get_db)):
    """
    Compliance with India DPDP Act 2023: Right to erasure ('Right to be forgotten').
    Purges all user records, health telemetry, devices, and chat history.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    try:
        # 1. Purge messages belonging to user's conversations first (avoids FK constraint failure)
        conv_ids = [c.id for c in db.query(Conversation.id).filter(Conversation.user_id == user_id).all()]
        if conv_ids:
            db.query(Message).filter(Message.conversation_id.in_(conv_ids)).delete(synchronize_session=False)
        db.query(Conversation).filter(Conversation.user_id == user_id).delete(synchronize_session=False)

        # 2. Purge health telemetry, meals, scores, recommendations, alerts, reminders, and connected devices
        db.query(Metric).filter(Metric.user_id == user_id).delete(synchronize_session=False)
        db.query(Meal).filter(Meal.user_id == user_id).delete(synchronize_session=False)
        db.query(HealthScore).filter(HealthScore.user_id == user_id).delete(synchronize_session=False)
        db.query(Recommendation).filter(Recommendation.user_id == user_id).delete(synchronize_session=False)
        db.query(Alert).filter(Alert.user_id == user_id).delete(synchronize_session=False)
        db.query(Reminder).filter(Reminder.user_id == user_id).delete(synchronize_session=False)
        db.query(Device).filter(Device.user_id == user_id).delete(synchronize_session=False)
        
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to erase user data: {str(e)}")

    return {"status": "success", "message": "All personal health metrics, telemetry, and chat logs have been permanently erased."}
