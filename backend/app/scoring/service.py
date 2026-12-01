import datetime
import json
from typing import Optional
from sqlalchemy.orm import Session
from app.models import User, Metric, HealthScore, Meal
from app.scoring.engine import compute_overall_health_score

def refresh_user_health_score(user_id: int, db: Session) -> Optional[HealthScore]:
    """
    Deterministically computes and updates the HealthScore for today based on recent user metrics and profile.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None
        
    today = datetime.date.today()
    today_start = datetime.datetime.combine(today, datetime.time.min)
    
    # 1. Fetch recent metrics
    recent_metrics = db.query(Metric).filter(Metric.user_id == user_id).order_by(Metric.timestamp.desc()).limit(100).all()
    metrics_dict = {}
    for m in reversed(recent_metrics):
        metrics_dict[m.metric_type] = m.value
        
    # 2. Check today's logged meals for calories and protein
    today_meals = db.query(Meal).filter(Meal.user_id == user_id, Meal.timestamp >= today_start).all()
    if today_meals:
        meal_cals = sum(m.calories for m in today_meals)
        meal_prot = sum(m.protein_g for m in today_meals)
        if meal_cals > 0:
            metrics_dict["calories"] = meal_cals
        if meal_prot > 0:
            metrics_dict["protein_g"] = meal_prot
            
    # 3. User profile parameters
    user_profile = {
        "age": user.age,
        "sex": user.sex,
        "weight_kg": user.weight_kg,
        "height_cm": user.height_cm,
        "known_conditions": user.known_conditions
    }
    
    calc = compute_overall_health_score(metrics_dict, user_profile)
    
    subscores_map = {s["name"]: s["score"] for s in calc.get("subscores", [])}
    
    # 4. Upsert today's HealthScore record
    score_rec = db.query(HealthScore).filter(HealthScore.user_id == user_id, HealthScore.date == today).first()
    if not score_rec:
        score_rec = HealthScore(user_id=user_id, date=today)
        db.add(score_rec)
        
    score_rec.overall_score = calc["overall_score"]
    score_rec.activity_subscore = subscores_map.get("Activity", 80.0)
    score_rec.sleep_subscore = subscores_map.get("Sleep", 80.0)
    score_rec.nutrition_subscore = subscores_map.get("Nutrition", 75.0)
    score_rec.heart_subscore = subscores_map.get("Heart & Vitals", 80.0)
    score_rec.body_subscore = subscores_map.get("Body Composition", 75.0)
    score_rec.mental_subscore = subscores_map.get("Mental Wellbeing", 75.0)
    score_rec.explanation = calc["explanation"]
    score_rec.top_wins = json.dumps(calc["top_wins"])
    score_rec.problem_areas = json.dumps(calc["problem_areas"])
    
    db.commit()
    db.refresh(score_rec)
    return score_rec
