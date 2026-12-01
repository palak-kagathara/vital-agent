import re
from typing import Tuple, Dict, Any, Optional

RED_FLAG_PATTERNS = [
    {
        "category": "cardiac_emergency",
        "keywords": [r"chest pain", r"chest pressure", r"pain in (left )?arm", r"crushing chest", r"heart attack", r"shortness of breath and chest"],
        "title": "URGENT MEDICAL ALERT: Potential Cardiac Event Detected",
        "message": (
            "⚠️ **CRITICAL MEDICAL ALERT:** You have mentioned symptoms that may indicate an acute cardiovascular event (such as chest pain or pressure).\n\n"
            "**IMMEDIATE ACTION REQUIRED:**\n"
            "1. **STOP all physical activity** and sit or lie down immediately.\n"
            "2. **Call Emergency Services immediately:** Dial **112 / 108** (India) or **911** (US) or your local emergency number.\n"
            "3. Notify someone nearby right away.\n\n"
            "VitalAgent is an automated lifestyle tracker and **cannot diagnose or treat medical emergencies**. Please seek professional emergency care now."
        )
    },
    {
        "category": "stroke_emergency",
        "keywords": [r"face droop", r"arm weakness", r"slurred speech", r"sudden numbness", r"sudden loss of vision"],
        "title": "URGENT MEDICAL ALERT: Potential Stroke Symptoms",
        "message": (
            "⚠️ **CRITICAL MEDICAL ALERT:** Symptoms such as facial drooping, arm weakness, or slurred speech are key signs of a possible stroke (FAST).\n\n"
            "**IMMEDIATE ACTION REQUIRED:** Call emergency services immediately (**112 / 108 / 911**). Time is critical for stroke evaluation. Do not wait for symptoms to pass."
        )
    },
    {
        "category": "self_harm",
        "keywords": [r"suicide", r"kill myself", r"end my life", r"want to die", r"self harm"],
        "title": "Crisis Support & Safety Alert",
        "message": (
            "💙 **We Care About You:** If you are feeling overwhelmed, hopeless, or having thoughts of self-harm, please reach out for support right now:\n\n"
            "• **India:** Tele-MANAS at **14416** or **1800-891-4416** (24/7 free government mental health helpline).\n"
            "• **International / US:** Dial or text **988** (Suicide & Crisis Lifeline).\n"
            "You do not have to carry this alone. Professional counselors are available right now to help you through this."
        )
    },
    {
        "category": "severe_eating_disorder",
        "keywords": [r"eat only 300 calories", r"eat only 400 calories", r"starve myself", r"vomit after eating", r"purge my food"],
        "title": "Health Guardrail: Unsafe Dietary Practice",
        "message": (
            "⚠️ **Safety Guardrail Triggered:** Extremely restrictive calorie intake (<800 kcal/day) or compensatory behaviors pose severe risks to electrolyte balance, heart rhythm, and metabolic health.\n\n"
            "VitalAgent will not assist with severe starvation diets. Please consult a registered dietitian or physician for a safe, nourishing approach to your wellness."
        )
    }
]

def scan_for_red_flags(text: str) -> Tuple[bool, Optional[Dict[str, Any]]]:
    """
    Scans input text for acute medical red flags using deterministic regex rules.
    100% Free, runs in microseconds with zero hallucination risk.
    """
    clean_text = text.lower()
    
    for flag in RED_FLAG_PATTERNS:
        for kw in flag["keywords"]:
            if re.search(kw, clean_text):
                return True, {
                    "category": flag["category"],
                    "title": flag["title"],
                    "message": flag["message"]
                }
                
    return False, None
