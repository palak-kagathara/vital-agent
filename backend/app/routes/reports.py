import json
import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, HealthScore, Reminder, Metric
from app.schemas import ReminderCreate, ReminderOut

router = APIRouter(prefix="/reports", tags=["Reports & Proactive Nudges"])

@router.get("/weekly")
def get_weekly_report(user_id: int = 1, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    # Get last 7 days of scores
    scores = db.query(HealthScore).filter(HealthScore.user_id == user_id).order_by(HealthScore.date.desc()).limit(7).all()
    if not scores:
        raise HTTPException(status_code=404, detail="No health scores found")
        
    avg_score = round(sum(s.overall_score for s in scores) / len(scores), 1)
    avg_sleep = round(sum(s.sleep_subscore for s in scores) / len(scores), 1)
    avg_act = round(sum(s.activity_subscore for s in scores) / len(scores), 1)
    avg_nut = round(sum(s.nutrition_subscore for s in scores) / len(scores), 1)
    avg_hrt = round(sum(s.heart_subscore for s in scores) / len(scores), 1)
    
    # Extract latest wins & focus areas
    latest = scores[0]
    wins = json.loads(latest.top_wins) if latest.top_wins else [
        "Consistent daily step goal attainment (>8,000 steps)",
        "Resting heart rate stable at 63 bpm"
    ]
    focus_areas = json.loads(latest.problem_areas) if latest.problem_areas else [
        "Bedtime regularity varied by >1 hour this week",
        "Afternoon hydration dips before 5 PM"
    ]
    
    return {
        "user_name": user.name,
        "week_label": f"Week of {scores[-1].date} to {scores[0].date}",
        "average_overall_score": avg_score,
        "status": "Good" if avg_score >= 72 else "Fair",
        "subscore_averages": {
            "activity": avg_act,
            "sleep": avg_sleep,
            "nutrition": avg_nut,
            "heart": avg_hrt
        },
        "daily_scores": [{"date": str(s.date), "score": s.overall_score} for s in reversed(scores)],
        "top_wins": wins,
        "focus_areas": focus_areas,
        "next_week_plan": [
            "Anchor 11:00 PM lights out for 5 consecutive nights",
            "Target 20g protein at breakfast (eggs/sprouted moong/curd)",
            "Take a 3-minute walking break after lunch"
        ],
        "doctor_disclaimer": "This weekly review summarizes personal wellness data and is not a medical diagnosis."
    }

@router.get("/reminders", response_model=list[ReminderOut])
def list_reminders(user_id: int = 1, db: Session = Depends(get_db)):
    return db.query(Reminder).filter(Reminder.user_id == user_id).all()

@router.post("/reminders", response_model=ReminderOut)
def create_reminder(payload: ReminderCreate, user_id: int = 1, db: Session = Depends(get_db)):
    rem = Reminder(
        user_id=user_id,
        title=payload.title,
        reminder_type=payload.reminder_type,
        scheduled_time=payload.scheduled_time,
        frequency=payload.frequency,
        is_active=True
    )
    db.add(rem)
    db.commit()
    db.refresh(rem)
    return rem

@router.delete("/reminders/{rem_id}")
def delete_reminder(rem_id: int, db: Session = Depends(get_db)):
    rem = db.query(Reminder).filter(Reminder.id == rem_id).first()
    if rem:
        db.delete(rem)
        db.commit()
    return {"status": "success"}
