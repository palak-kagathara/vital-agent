from typing import Dict, Any

def generate_score_explanation(today_score: Dict[str, Any], baseline_score: float = 75.0) -> str:
    """
    Translates mathematical score deltas into actionable, empathetic health coaching explanations.
    """
    overall = today_score["overall_score"]
    delta = round(overall - baseline_score, 1)
    subscores = today_score["subscores"]
    
    if delta > 3.0:
        headline = f"🎉 Great day! Your score rose by +{delta} points above your rolling baseline of {baseline_score}."
    elif delta < -3.0:
        headline = f"⚠️ Recovery check: Your score dipped by {abs(delta)} points below your baseline of {baseline_score}."
    else:
        headline = f"✨ Steady progress: Your score is holding stable at {overall}/100 right on your baseline."
        
    drivers = []
    for sub in subscores:
        if sub["status"] == "needs_attention":
            drivers.append(f"• {sub['name']} ({sub['score']}/100): {sub['explanation']}")
        elif sub["status"] == "optimal":
            drivers.append(f"• {sub['name']} win ({sub['score']}/100): {sub['explanation']}")
            
    drivers_text = "\n".join(drivers[:3])
    return f"{headline}\n\n**Key Score Drivers:**\n{drivers_text}"
