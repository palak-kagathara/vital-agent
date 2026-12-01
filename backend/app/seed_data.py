import datetime
import json
from app.database import engine, Base, SessionLocal
from app.models import User, Metric, Meal, HealthScore, Recommendation, Alert, Reminder, Device
from app.scoring.engine import compute_overall_health_score

def seed_database(force=False):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    # Check if already seeded
    existing_user = db.query(User).first()
    if existing_user and not force:
        print("[Seed] Database already contains records. Skipping seed.")
        db.close()
        return
        
    if force:
        # Clear previous data
        db.query(Metric).delete()
        db.query(Meal).delete()
        db.query(HealthScore).delete()
        db.query(Recommendation).delete()
        db.query(Alert).delete()
        db.query(Reminder).delete()
        db.query(Device).delete()
        db.query(User).delete()
        db.commit()
        
    print("[Seed] Seeding realistic 14-day health data for Persona: Busy Bharat...")
    
    # 1. Create User
    user = User(
        name="Bharat Sharma",
        email="bharat@vitalagent.local",
        age=35,
        sex="male",
        height_cm=175.0,
        weight_kg=76.5,
        primary_goal="improve_energy_and_sleep",
        diet_type="vegetarian",
        activity_level="moderate",
        known_conditions="Mild Hypertension",
        allergies="None",
        consent_data_processing=True,
        consent_dpdp_act=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # 2. Add Device
    device1 = Device(
        user_id=user.id,
        source="google_health_connect",
        device_name="Pixel Watch & Health Connect",
        is_connected=True,
        last_sync=datetime.datetime.utcnow()
    )
    db.add(device1)
    
    # 3. Add 14 Days of Realistic Metrics
    today = datetime.date.today()
    base_metrics = [
        {"steps": 7400, "sleep": 6.8, "rhr": 65, "hrv": 49, "cals": 2100, "water": 2100, "active": 28, "stress": 4.5},
        {"steps": 8200, "sleep": 7.1, "rhr": 64, "hrv": 52, "cals": 2050, "water": 2400, "active": 35, "stress": 4.0},
        {"steps": 6100, "sleep": 5.9, "rhr": 68, "hrv": 44, "cals": 2250, "water": 1800, "active": 20, "stress": 6.5},
        {"steps": 9400, "sleep": 7.4, "rhr": 63, "hrv": 55, "cals": 2000, "water": 2600, "active": 42, "stress": 3.5},
        {"steps": 10500, "sleep": 7.8, "rhr": 62, "hrv": 58, "cals": 1950, "water": 2700, "active": 48, "stress": 3.0},
        {"steps": 8800, "sleep": 7.2, "rhr": 64, "hrv": 51, "cals": 2150, "water": 2300, "active": 36, "stress": 4.0},
        {"steps": 7900, "sleep": 6.7, "rhr": 66, "hrv": 48, "cals": 2100, "water": 2200, "active": 30, "stress": 4.5},
        {"steps": 8500, "sleep": 7.3, "rhr": 63, "hrv": 53, "cals": 2050, "water": 2500, "active": 38, "stress": 3.8},
        {"steps": 9200, "sleep": 7.5, "rhr": 62, "hrv": 56, "cals": 1980, "water": 2600, "active": 40, "stress": 3.2},
        {"steps": 6700, "sleep": 6.1, "rhr": 67, "hrv": 45, "cals": 2300, "water": 1900, "active": 22, "stress": 5.8},
        {"steps": 8900, "sleep": 7.2, "rhr": 64, "hrv": 52, "cals": 2020, "water": 2400, "active": 35, "stress": 4.0},
        {"steps": 10200, "sleep": 7.7, "rhr": 62, "hrv": 57, "cals": 1950, "water": 2800, "active": 45, "stress": 3.0},
        {"steps": 8400, "sleep": 7.0, "rhr": 65, "hrv": 50, "cals": 2080, "water": 2300, "active": 32, "stress": 4.2},
        {"steps": 9100, "sleep": 7.4, "rhr": 63, "hrv": 54, "cals": 2040, "water": 2500, "active": 38, "stress": 3.5},
    ]
    
    for i, m in enumerate(base_metrics):
        day_date = today - datetime.timedelta(days=(13 - i))
        day_dt = datetime.datetime.combine(day_date, datetime.time(20, 0))
        
        # Add metrics
        db.add(Metric(user_id=user.id, metric_type="steps", value=m["steps"], unit="count", timestamp=day_dt, source="google_health_connect"))
        db.add(Metric(user_id=user.id, metric_type="sleep_hours", value=m["sleep"], unit="hours", timestamp=day_dt, source="google_health_connect"))
        db.add(Metric(user_id=user.id, metric_type="resting_hr", value=m["rhr"], unit="bpm", timestamp=day_dt, source="google_health_connect"))
        db.add(Metric(user_id=user.id, metric_type="hrv", value=m["hrv"], unit="ms", timestamp=day_dt, source="google_health_connect"))
        db.add(Metric(user_id=user.id, metric_type="calories", value=m["cals"], unit="kcal", timestamp=day_dt, source="manual_entry"))
        db.add(Metric(user_id=user.id, metric_type="water_ml", value=m["water"], unit="ml", timestamp=day_dt, source="manual_entry"))
        db.add(Metric(user_id=user.id, metric_type="active_minutes", value=m["active"], unit="minutes", timestamp=day_dt, source="google_health_connect"))
        db.add(Metric(user_id=user.id, metric_type="stress_level", value=m["stress"], unit="index_10", timestamp=day_dt, source="manual_entry"))
        
        # Calculate daily health score
        score_res = compute_overall_health_score(
            metrics_dict={
                "steps": m["steps"],
                "active_minutes": m["active"],
                "sleep_hours": m["sleep"],
                "sleep_consistency": 85.0,
                "calories": m["cals"],
                "protein_g": 88.0,
                "water_ml": m["water"],
                "resting_hr": m["rhr"],
                "hrv": m["hrv"],
                "bp_systolic": 124.0,
                "bp_diastolic": 82.0,
                "stress_level": m["stress"],
                "mood_score": 7.5
            },
            user_profile={
                "weight_kg": user.weight_kg,
                "height_cm": user.height_cm
            }
        )
        
        # Sub-score mapping
        subs = {s["name"]: s["score"] for s in score_res["subscores"]}
        hs = HealthScore(
            user_id=user.id,
            date=day_date,
            overall_score=score_res["overall_score"],
            activity_subscore=subs.get("Activity", 80.0),
            sleep_subscore=subs.get("Sleep", 75.0),
            nutrition_subscore=subs.get("Nutrition", 75.0),
            heart_subscore=subs.get("Heart & Vitals", 80.0),
            body_subscore=subs.get("Body Composition", 82.0),
            mental_subscore=subs.get("Mental Wellbeing", 75.0),
            explanation=score_res["explanation"],
            top_wins=json.dumps(score_res["top_wins"]),
            problem_areas=json.dumps(score_res["problem_areas"]),
            calculated_at=day_dt
        )
        db.add(hs)
        
    # 4. Add Today's Meals
    db.add(Meal(user_id=user.id, meal_name="Rolled Oatmeal with Almonds & Banana", meal_type="breakfast", calories=330, protein_g=8.5, carbs_g=55.0, fat_g=9.8, fiber_g=8.2))
    db.add(Meal(user_id=user.id, meal_name="Yellow Dal Tadka + 2 Whole Wheat Rotis + Curd", meal_type="lunch", calories=440, protein_g=17.5, carbs_g=58.0, fat_g=12.2, fiber_g=8.5))
    db.add(Meal(user_id=user.id, meal_name="Paneer Tikka with Grilled Bell Peppers", meal_type="dinner", calories=380, protein_g=22.0, carbs_g=12.0, fat_g=24.0, fiber_g=4.0))
    
    # 5. Add Active Recommendations
    db.add(Recommendation(
        user_id=user.id,
        title="Anchor 11:00 PM Bedtime Routine",
        text="Dim overhead lights at 10:15 PM and disconnect from work Slack by 10:00 PM to stabilize your sleep consistency score.",
        category="sleep",
        reason="Your bedtime varied by 1.6 hours this week, depressing your Sleep sub-score to 68/100.",
        priority="high",
        status="pending"
    ))
    db.add(Recommendation(
        user_id=user.id,
        title="3-Minute Post-Lunch Walk",
        text="Take a brisk 3-minute walking lap around your office or home hallway after finishing lunch.",
        category="activity",
        reason="WHO physical activity guidelines show breaking prolonged sitting reduces postprandial glycemic spikes by ~22%.",
        priority="medium",
        status="accepted"
    ))
    db.add(Recommendation(
        user_id=user.id,
        title="Boost Morning Protein to 20g",
        text="Add 1 cup of thick curd or sprouted moong salad to your breakfast to meet your 98g daily protein target.",
        category="nutrition",
        reason="ICMR-NIN guidelines recommend balanced protein distribution to prevent afternoon energy slumps.",
        priority="medium",
        status="pending"
    ))
    
    # 6. Add Reminders
    db.add(Reminder(user_id=user.id, title="Morning Readiness Brief", reminder_type="morning_brief", scheduled_time="07:30", is_active=True))
    db.add(Reminder(user_id=user.id, title="Desk Mobility Break", reminder_type="walk_break", scheduled_time="14:30", is_active=True))
    db.add(Reminder(user_id=user.id, title="Hydration Target (Glass 6)", reminder_type="hydration", scheduled_time="16:00", is_active=True))
    db.add(Reminder(user_id=user.id, title="Digital Wind-Down", reminder_type="bedtime", scheduled_time="22:15", is_active=True))
    
    db.commit()
    db.close()
    print("[Seed] Successfully seeded 14-day health history!")

if __name__ == "__main__":
    seed_database()
