import math
from typing import Dict, Any, List

def calculate_activity_score(steps: float, active_minutes: float) -> tuple[float, str]:
    """
    Steps target: 10,000 steps = 100 pts.
    Active minutes target: 45 min = 100 pts.
    Weighted: 60% steps, 40% active minutes.
    """
    step_score = min(100.0, (steps / 10000.0) * 100.0) if steps > 0 else 20.0
    active_score = min(100.0, (active_minutes / 45.0) * 100.0) if active_minutes > 0 else 20.0
    total = (0.6 * step_score) + (0.4 * active_score)
    
    explanation = f"{int(steps):,} steps ({int(step_score)}/100) and {int(active_minutes)} active mins ({int(active_score)}/100)"
    return round(total, 1), explanation

def calculate_sleep_score(duration_hours: float, consistency_pct: float = 85.0) -> tuple[float, str]:
    """
    Optimal sleep: 7.0 - 8.5 hours.
    Deductions for sleep deprivation (<6h) or excessive hypersomnia (>9.5h).
    """
    if duration_hours <= 0:
        return 30.0, "No sleep data logged today."
    
    if 7.0 <= duration_hours <= 8.5:
        duration_score = 100.0
    elif 6.0 <= duration_hours < 7.0:
        duration_score = 80.0 - ((7.0 - duration_hours) * 20.0)
    elif duration_hours < 6.0:
        duration_score = max(20.0, 60.0 - ((6.0 - duration_hours) * 15.0))
    elif 8.5 < duration_hours <= 9.5:
        duration_score = 90.0 - ((duration_hours - 8.5) * 15.0)
    else:
        duration_score = 70.0
        
    total = (0.7 * duration_score) + (0.3 * consistency_pct)
    explanation = f"{duration_hours:.1f} hrs sleep (target: 7-8.5 hrs) with {int(consistency_pct)}% sleep consistency"
    return round(total, 1), explanation

def calculate_nutrition_score(calories: float, target_calories: float, protein_g: float, target_protein: float, water_ml: float) -> tuple[float, str]:
    """
    Calorie compliance within +/- 10% = 100 pts.
    Protein compliance (1.2g/kg default) = 100 pts.
    Hydration (target 2500ml) = 100 pts.
    """
    if calories <= 0:
        cal_score = 40.0
    else:
        diff_pct = abs(calories - target_calories) / target_calories
        cal_score = max(30.0, 100.0 - (diff_pct * 120.0))
        
    prot_score = min(100.0, (protein_g / max(1.0, target_protein)) * 100.0) if protein_g > 0 else 30.0
    water_score = min(100.0, (water_ml / 2500.0) * 100.0) if water_ml > 0 else 40.0
    
    total = (0.45 * cal_score) + (0.35 * prot_score) + (0.20 * water_score)
    explanation = f"{int(calories)} kcal (target: {int(target_calories)}), {int(protein_g)}g protein (target: {int(target_protein)}g), {int(water_ml)}ml water"
    return round(total, 1), explanation

def calculate_heart_score(rhr: float, hrv: float, bp_systolic: float = 120.0, bp_diastolic: float = 80.0) -> tuple[float, str]:
    """
    Resting Heart Rate (RHR): 50-65 bpm = 100, 66-75 = 85, 76-85 = 70, >85 = 45.
    HRV (ms): >55 = 100, 40-55 = 85, 25-40 = 65, <25 = 45.
    BP: Normal <= 120/80 = 100. Elevated 120-129/<80 = 85. Stage 1 130-139/80-89 = 65.
    """
    if rhr <= 0:
        rhr = 68.0
    if hrv <= 0:
        hrv = 48.0
        
    if 50 <= rhr <= 65:
        rhr_score = 100.0
    elif 65 < rhr <= 74:
        rhr_score = 88.0
    elif 74 < rhr <= 84:
        rhr_score = 70.0
    else:
        rhr_score = 45.0
        
    if hrv >= 55:
        hrv_score = 100.0
    elif hrv >= 40:
        hrv_score = 85.0
    elif hrv >= 25:
        hrv_score = 65.0
    else:
        hrv_score = 45.0
        
    if bp_systolic <= 120 and bp_diastolic <= 80:
        bp_score = 100.0
    elif bp_systolic <= 129 and bp_diastolic <= 80:
        bp_score = 85.0
    elif bp_systolic <= 139 or bp_diastolic <= 89:
        bp_score = 65.0
    else:
        bp_score = 45.0
        
    total = (0.45 * rhr_score) + (0.35 * hrv_score) + (0.20 * bp_score)
    explanation = f"RHR: {int(rhr)} bpm, HRV: {int(hrv)} ms, BP: {int(bp_systolic)}/{int(bp_diastolic)} mmHg"
    return round(total, 1), explanation

def calculate_body_score(bmi: float, weight_kg: float, target_weight_kg: float = 72.0) -> tuple[float, str]:
    """
    BMI: 18.5 - 24.9 = 100.
    25.0 - 27.5 = 80.
    27.5 - 29.9 = 65.
    >30.0 = 50.
    """
    if 18.5 <= bmi <= 24.9:
        bmi_score = 100.0
    elif 25.0 <= bmi <= 27.5:
        bmi_score = 82.0
    elif 27.5 < bmi <= 29.9:
        bmi_score = 68.0
    else:
        bmi_score = 50.0
        
    explanation = f"BMI: {bmi:.1f} (Normal range 18.5 - 24.9), Weight: {weight_kg:.1f} kg"
    return round(bmi_score, 1), explanation

def calculate_mental_score(stress_level: float, mood_score: float = 8.0) -> tuple[float, str]:
    """
    Stress Level: 1-10 (lower is better).
    Mood Score: 1-10 (higher is better).
    """
    # Inverse stress
    stress_score = max(20.0, 100.0 - (stress_level * 8.0))
    mood_score_scaled = min(100.0, max(20.0, mood_score * 10.0))
    
    total = (0.6 * stress_score) + (0.4 * mood_score_scaled)
    explanation = f"Stress: {stress_level:.1f}/10, Mood log: {mood_score:.1f}/10"
    return round(total, 1), explanation

def compute_overall_health_score(metrics_dict: Dict[str, Any], user_profile: Dict[str, Any]) -> Dict[str, Any]:
    """
    PRD Section 7 Weights:
    - Activity: 25%
    - Sleep: 25%
    - Nutrition: 20%
    - Heart & Vitals: 15%
    - Body Composition: 10%
    - Mental Wellbeing: 5%
    """
    steps = metrics_dict.get("steps", 7200.0)
    active_mins = metrics_dict.get("active_minutes", 32.0)
    sleep_hours = metrics_dict.get("sleep_hours", 7.2)
    sleep_consistency = metrics_dict.get("sleep_consistency", 84.0)
    
    weight = user_profile.get("weight_kg", 76.0)
    height_m = user_profile.get("height_cm", 175.0) / 100.0
    bmi = weight / (height_m * height_m)
    
    target_cal = 2100.0
    target_prot = weight * 1.3
    
    calories = metrics_dict.get("calories", 2050.0)
    protein_g = metrics_dict.get("protein_g", 85.0)
    water_ml = metrics_dict.get("water_ml", 2200.0)
    
    rhr = metrics_dict.get("resting_hr", 64.0)
    hrv = metrics_dict.get("hrv", 52.0)
    bp_sys = metrics_dict.get("bp_systolic", 124.0)
    bp_dia = metrics_dict.get("bp_diastolic", 82.0)
    
    stress = metrics_dict.get("stress_level", 4.0)
    mood = metrics_dict.get("mood_score", 7.5)
    
    act_s, act_exp = calculate_activity_score(steps, active_mins)
    slp_s, slp_exp = calculate_sleep_score(sleep_hours, sleep_consistency)
    nut_s, nut_exp = calculate_nutrition_score(calories, target_cal, protein_g, target_prot, water_ml)
    hrt_s, hrt_exp = calculate_heart_score(rhr, hrv, bp_sys, bp_dia)
    bdy_s, bdy_exp = calculate_body_score(bmi, weight)
    mnt_s, mnt_exp = calculate_mental_score(stress, mood)
    
    weights = {
        "activity": 0.25,
        "sleep": 0.25,
        "nutrition": 0.20,
        "heart": 0.15,
        "body": 0.10,
        "mental": 0.05
    }
    
    overall = (
        (act_s * weights["activity"]) +
        (slp_s * weights["sleep"]) +
        (nut_s * weights["nutrition"]) +
        (hrt_s * weights["heart"]) +
        (bdy_s * weights["body"]) +
        (mnt_s * weights["mental"])
    )
    overall = round(overall, 1)
    
    status = "Excellent" if overall >= 85 else "Good" if overall >= 72 else "Fair" if overall >= 58 else "Needs Attention"
    
    # Identify top wins and problem areas
    sub_scores = [
        {"name": "Sleep", "score": slp_s, "weight_pct": 25, "key_metric": f"{sleep_hours:.1f} hrs", "explanation": slp_exp},
        {"name": "Activity", "score": act_s, "weight_pct": 25, "key_metric": f"{int(steps):,} steps", "explanation": act_exp},
        {"name": "Nutrition", "score": nut_s, "weight_pct": 20, "key_metric": f"{int(calories)} kcal", "explanation": nut_exp},
        {"name": "Heart & Vitals", "score": hrt_s, "weight_pct": 15, "key_metric": f"{int(rhr)} bpm RHR", "explanation": hrt_exp},
        {"name": "Body Composition", "score": bdy_s, "weight_pct": 10, "key_metric": f"{bmi:.1f} BMI", "explanation": bdy_exp},
        {"name": "Mental Wellbeing", "score": mnt_s, "weight_pct": 5, "key_metric": f"Stress {stress}/10", "explanation": mnt_exp},
    ]
    
    for s in sub_scores:
        if s["score"] >= 80:
            s["status"] = "optimal"
        elif s["score"] >= 65:
            s["status"] = "fair"
        else:
            s["status"] = "needs_attention"
            
    sorted_by_score = sorted(sub_scores, key=lambda x: x["score"], reverse=True)
    top_wins = [f"{s['name']}: {s['score']}/100 ({s['explanation']})" for s in sorted_by_score[:2]]
    problem_areas = [f"{s['name']}: {s['score']}/100 ({s['explanation']})" for s in sorted_by_score[-2:] if s["score"] < 75]
    
    explanation = (
        f"Your Health Performance Score is {overall}/100 ({status}). "
        f"Strong performance in {sorted_by_score[0]['name']} ({sorted_by_score[0]['score']}/100). "
    )
    if problem_areas:
        explanation += f"Opportunity to improve in {sorted_by_score[-1]['name']} ({sorted_by_score[-1]['score']}/100)."
    else:
        explanation += "All pillars are tracking smoothly within healthy guideline ranges."
        
    return {
        "overall_score": overall,
        "status": status,
        "subscores": sub_scores,
        "explanation": explanation,
        "top_wins": top_wins,
        "problem_areas": problem_areas
    }
