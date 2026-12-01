import json
import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, HealthScore, Recommendation, Metric
from app.schemas import HealthScoreOut, SubScoreItem, RecommendationOut, UserUpdate, UserOut
from app.scoring.service import refresh_user_health_score
from app.scoring.engine import compute_overall_health_score
from app.scoring.explain import generate_score_explanation

router = APIRouter(prefix="/health", tags=["Health & Scores"])

@router.get("/dashboard")
def get_health_dashboard(user_id: int = 1, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    latest_score = db.query(HealthScore).filter(HealthScore.user_id == user_id).order_by(HealthScore.date.desc()).first()
    
    # 7-day trend
    score_history = db.query(HealthScore).filter(HealthScore.user_id == user_id).order_by(HealthScore.date.asc()).limit(14).all()
    trend = [{"date": str(s.date), "overall": s.overall_score, "activity": s.activity_subscore, "sleep": s.sleep_subscore, "heart": s.heart_subscore} for s in score_history]
    
    # Active recommendations
    recs = db.query(Recommendation).filter(Recommendation.user_id == user_id).order_by(Recommendation.priority.desc()).limit(3).all()
    
    # Recent metrics
    metrics = db.query(Metric).filter(Metric.user_id == user_id).order_by(Metric.timestamp.desc()).limit(20).all()
    recent_metrics_dict = {}
    for m in metrics:
        if m.metric_type not in recent_metrics_dict:
            recent_metrics_dict[m.metric_type] = {"value": m.value, "unit": m.unit, "timestamp": str(m.timestamp)}
            
    subscores_list = []
    if latest_score:
        subscores_list = [
            SubScoreItem(name="Activity", score=latest_score.activity_subscore, weight_pct=25, status="optimal" if latest_score.activity_subscore >= 80 else "fair", key_metric="Steps & Active Mins", explanation="Tracked via sensor sync"),
            SubScoreItem(name="Sleep", score=latest_score.sleep_subscore, weight_pct=25, status="optimal" if latest_score.sleep_subscore >= 80 else "fair", key_metric="Sleep Consistency", explanation="Bedtime regular window"),
            SubScoreItem(name="Nutrition", score=latest_score.nutrition_subscore, weight_pct=20, status="optimal" if latest_score.nutrition_subscore >= 80 else "fair", key_metric="Calories & Protein", explanation="Daily macro balance"),
            SubScoreItem(name="Heart & Vitals", score=latest_score.heart_subscore, weight_pct=15, status="optimal" if latest_score.heart_subscore >= 80 else "fair", key_metric="Resting HR & HRV", explanation="Cardiovascular recovery"),
            SubScoreItem(name="Body Composition", score=latest_score.body_subscore, weight_pct=10, status="optimal" if latest_score.body_subscore >= 80 else "fair", key_metric="BMI & Weight", explanation=f"{user.weight_kg}kg, BMI {user.weight_kg / ((user.height_cm/100)**2):.1f}"),
            SubScoreItem(name="Mental Wellbeing", score=latest_score.mental_subscore, weight_pct=5, status="optimal" if latest_score.mental_subscore >= 80 else "fair", key_metric="Stress Index", explanation="Daily mood & stress check-in")
        ]
    else:
        # Default starting cards for fresh accounts
        subscores_list = [
            SubScoreItem(name="Activity", score=70.0, weight_pct=25, status="fair", key_metric="0 steps", explanation="Log steps to calculate score"),
            SubScoreItem(name="Sleep", score=70.0, weight_pct=25, status="fair", key_metric="0 hrs", explanation="Log sleep to calculate score"),
            SubScoreItem(name="Nutrition", score=70.0, weight_pct=20, status="fair", key_metric="0 kcal", explanation="Log meals to track macros"),
            SubScoreItem(name="Heart & Vitals", score=75.0, weight_pct=15, status="fair", key_metric="Resting HR", explanation="Optimal range is 60-72 bpm"),
            SubScoreItem(name="Body Composition", score=80.0, weight_pct=10, status="optimal", key_metric=f"{user.weight_kg} kg", explanation=f"BMI {user.weight_kg / ((user.height_cm/100)**2):.1f}"),
            SubScoreItem(name="Mental Wellbeing", score=75.0, weight_pct=5, status="fair", key_metric="Energy & Mood", explanation="Daily check-in")
        ]
        
    return {
        "user": {
            "id": user.id,
            "name": user.name,
            "age": user.age,
            "primary_goal": user.primary_goal,
            "weight_kg": user.weight_kg,
            "height_cm": user.height_cm
        },
        "score": {
            "overall_score": latest_score.overall_score if latest_score else 75.0,
            "status": "Good" if (latest_score and latest_score.overall_score >= 72) else "Fair",
            "date": str(latest_score.date) if latest_score else str(datetime.date.today()),
            "subscores": subscores_list,
            "explanation": latest_score.explanation if latest_score else "Baseline score",
            "top_wins": json.loads(latest_score.top_wins) if latest_score and latest_score.top_wins else [],
            "problem_areas": json.loads(latest_score.problem_areas) if latest_score and latest_score.problem_areas else []
        },
        "trend": trend,
        "recommendations": [{"id": r.id, "title": r.title, "text": r.text, "category": r.category, "reason": r.reason, "priority": r.priority, "status": r.status} for r in recs],
        "recent_metrics": recent_metrics_dict
    }

@router.get("/recommendations")
def get_recommendations(user_id: int = 1, db: Session = Depends(get_db)):
    recs = db.query(Recommendation).filter(Recommendation.user_id == user_id).all()
    return recs

@router.post("/recommendations/{rec_id}/action")
def update_recommendation(rec_id: int, action: str, db: Session = Depends(get_db)):
    rec = db.query(Recommendation).filter(Recommendation.id == rec_id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    if action in ["accepted", "completed", "dismissed"]:
        rec.status = action
        db.commit()
    return {"status": "success", "recommendation_id": rec_id, "new_status": rec.status}

@router.put("/profile", response_model=UserOut)
def update_user_profile(payload: UserUpdate, user_id: int = 1, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    for field, val in payload.model_dump(exclude_unset=True).items():
        if val is not None:
            setattr(user, field, val)
            
    db.commit()
    db.refresh(user)
    refresh_user_health_score(user_id, db)
    return user

@router.post("/api-key")
def save_groq_api_key(data: dict):
    """
    Saves Groq API Key dynamically from the frontend Settings.
    """
    import os
    from app.config import settings
    key = data.get("groq_api_key", "").strip()
    if not key:
        raise HTTPException(status_code=400, detail="API Key cannot be empty.")
    
    os.environ["GROQ_API_KEY"] = key
    settings.GROQ_API_KEY = key
    settings.DEFAULT_LLM_PROVIDER = "groq"
    
    # Save to .env
    backend_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    env_file = os.path.join(backend_root, ".env")
    try:
        with open(env_file, "w", encoding="utf-8") as f:
            f.write(f"GROQ_API_KEY={key}\nGROQ_MODEL=llama-3.3-70b-versatile\nDEFAULT_LLM_PROVIDER=groq\n")
    except Exception as e:
        print("Could not persist to .env:", e)
        
    return {"status": "success", "message": "Groq API key activated successfully for Llama 3.3!"}

@router.post("/seed-demo")
def reload_demo_data():
    """
    Reloads 14-day sample demo data on demand.
    """
    from app.seed_data import seed_database
    seed_database(force=True)
    return {"status": "success", "message": "Demo data reloaded successfully!"}
