import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Meal, User
from app.schemas import MealCreate, MealOut
from app.services.food_service import search_food

router = APIRouter(prefix="/nutrition", tags=["Nutrition & Meals"])

@router.get("/search")
def search_food_items(q: str = Query(..., min_length=2)):
    return search_food(q)

@router.post("/log-meal", response_model=MealOut)
def log_meal(payload: MealCreate, user_id: int = 1, db: Session = Depends(get_db)):
    meal = Meal(
        user_id=user_id,
        meal_name=payload.meal_name,
        meal_type=payload.meal_type,
        calories=payload.calories,
        protein_g=payload.protein_g,
        carbs_g=payload.carbs_g,
        fat_g=payload.fat_g,
        fiber_g=payload.fiber_g,
        notes=payload.notes,
        timestamp=payload.timestamp or datetime.datetime.utcnow()
    )
    db.add(meal)
    db.commit()
    db.refresh(meal)
    return meal

@router.get("/today")
def get_today_meals(user_id: int = 1, db: Session = Depends(get_db)):
    today_start = datetime.datetime.combine(datetime.date.today(), datetime.time.min)
    meals = db.query(Meal).filter(Meal.user_id == user_id, Meal.timestamp >= today_start).order_by(Meal.timestamp.asc()).all()
    
    total_cal = sum(m.calories for m in meals)
    total_prot = sum(m.protein_g for m in meals)
    total_carbs = sum(m.carbs_g for m in meals)
    total_fat = sum(m.fat_g for m in meals)
    total_fiber = sum(m.fiber_g for m in meals)
    
    user = db.query(User).filter(User.id == user_id).first()
    target_cal = 2100.0
    target_prot = (user.weight_kg if user else 75.0) * 1.3
    
    return {
        "date": str(datetime.date.today()),
        "meals": meals,
        "totals": {
            "calories": round(total_cal, 1),
            "protein_g": round(total_prot, 1),
            "carbs_g": round(total_carbs, 1),
            "fat_g": round(total_fat, 1),
            "fiber_g": round(total_fiber, 1)
        },
        "targets": {
            "calories": target_cal,
            "protein_g": round(target_prot, 1)
        }
    }
