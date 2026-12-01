import os
from typing import List, Dict, Any, Optional
from app.config import settings

class UnifiedLLMClient:
    def __init__(self):
        self.provider = settings.DEFAULT_LLM_PROVIDER
        self.groq_key = settings.GROQ_API_KEY or os.getenv("GROQ_API_KEY", "")
        self.gemini_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
        
    def generate(self, prompt: str, system_prompt: str = "", context: Dict[str, Any] = None) -> str:
        """
        Executes reasoning using Groq (Free & Fast), Google Gemini (Free), or the local deterministic clinical coach.
        """
        # Reload keys in case updated via .env
        self.groq_key = settings.GROQ_API_KEY or os.getenv("GROQ_API_KEY", "")
        self.gemini_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
        self.provider = settings.DEFAULT_LLM_PROVIDER or os.getenv("DEFAULT_LLM_PROVIDER", "groq" if self.groq_key else "offline_engine")

        # 1. Try Groq (Primary if key is provided or configured as provider)
        if (self.provider == "groq" and self.groq_key) or (self.groq_key and not self.gemini_key):
            try:
                from langchain_groq import ChatGroq
                from langchain_core.messages import SystemMessage, HumanMessage
                llm = ChatGroq(
                    groq_api_key=self.groq_key,
                    model_name=getattr(settings, "GROQ_MODEL", "llama-3.3-70b-versatile"),
                    temperature=0.3
                )
                system_content = f"{system_prompt}\n\nClinical/User Context: {context}" if context else system_prompt
                messages = [
                    SystemMessage(content=system_content),
                    HumanMessage(content=prompt)
                ]
                response = llm.invoke(messages)
                return response.content
            except Exception as e:
                print(f"[LLM Provider] Groq call failed, falling back: {e}")

        # 2. Try Google Gemini if configured or Groq not available
        if self.gemini_key:
            try:
                from langchain_google_genai import ChatGoogleGenerativeAI
                llm = ChatGoogleGenerativeAI(
                    model="gemini-2.0-flash",
                    google_api_key=self.gemini_key,
                    temperature=0.3
                )
                full_prompt = f"System: {system_prompt}\n\nContext: {context}\n\nUser: {prompt}"
                response = llm.invoke(full_prompt)
                return response.content
            except Exception as e:
                print(f"[LLM Provider] Gemini call failed, falling back: {e}")

        # 3. If Groq key is present but wasn't caught above, try it
        if self.groq_key:
            try:
                from langchain_groq import ChatGroq
                from langchain_core.messages import SystemMessage, HumanMessage
                llm = ChatGroq(
                    groq_api_key=self.groq_key,
                    model_name=getattr(settings, "GROQ_MODEL", "llama-3.3-70b-versatile"),
                    temperature=0.3
                )
                system_content = f"{system_prompt}\n\nClinical/User Context: {context}" if context else system_prompt
                messages = [
                    SystemMessage(content=system_content),
                    HumanMessage(content=prompt)
                ]
                response = llm.invoke(messages)
                return response.content
            except Exception as e:
                print(f"[LLM Provider] Groq call failed: {e}")
                
        # Local Deterministic Clinical Coach AI Engine (Zero Cost, Offline, 100% Private)
        return self._fallback_clinical_coach(prompt, context)
        
    def _fallback_clinical_coach(self, prompt: str, context: Optional[Dict[str, Any]]) -> str:
        context = context or {}
        score_data = context.get("health_score", {})
        overall = score_data.get("overall_score", 78.0)
        user_name = context.get("user_name", "Friend")
        citations = context.get("citations", [])
        guidelines = context.get("guidelines", [])
        
        prompt_lower = prompt.lower()
        
        # 1. Topic: Water & Hydration
        if any(k in prompt_lower for k in ["water", "hydration", "drink", "thirsty"]):
            return (
                f"Hello {user_name}! Here is your personalized hydration guidance:\n\n"
                f"💧 **Why Hydration Matters:**\n"
                f"Even 1-2% mild dehydration causes brain fog, false hunger cravings, and sluggish muscle recovery. "
                f"Your daily target is **2.5 to 3.0 Liters** of clean water.\n\n"
                f"🎯 **Actionable Hydration Routine:**\n"
                f"1. Drink 500ml (2 glasses) of room-temperature water right after waking up to restart digestion.\n"
                f"2. Keep a 1L water bottle at your desk and finish one bottle before lunch, and one before 5:00 PM.\n"
                f"3. Taper off heavy liquid intake after 8:30 PM so nighttime bathroom trips do not disrupt deep sleep."
            )

        # 2. Topic: Weight Loss / Fat Loss
        elif any(k in prompt_lower for k in ["lose weight", "weight loss", "fat loss", "belly fat", "burn fat"]):
            return (
                f"Hello {user_name}, reviewing your weight management strategy:\n\n"
                f"⚖️ **Evidence-Based Fat Loss (ICMR & WHO Principles):**\n"
                f"Sustainable fat loss does not come from starvation diets; it comes from a manageable **300-400 kcal deficit** combined with sufficient protein.\n\n"
                f"🎯 **Your 3 Daily Rules:**\n"
                f"1. **Keep Protein High:** Aim for ~1.2g to 1.4g of protein per kg of body weight (e.g. paneer, curd, lentils, eggs). Protein keeps you full and prevents muscle loss.\n"
                f"2. **Liquid Calories:** Cut sodas, fruit juices, and sugary chai/coffee. This easily removes 250 wasted calories a day.\n"
                f"3. **Non-Exercise Steps (NEAT):** Target at least 8,000 steps daily. Walking burns fat without creating extreme hunger spikes."
            )

        # 3. Topic: Muscle Gain / Gym / Strength
        elif any(k in prompt_lower for k in ["muscle", "gain muscle", "bulk", "strength", "hypertrophy", "gym workout"]):
            return (
                f"Hello {user_name}, here is your strength & muscle-building protocol:\n\n"
                f"💪 **Hypertrophy Principles:**\n"
                f"Muscles grow when they experience progressive mechanical tension, adequate protein synthesis, and deep sleep recovery.\n\n"
                f"🎯 **Action Plan:**\n"
                f"1. **Protein Target:** Target 1.4g - 1.6g protein per kg body weight split evenly across 3-4 meals.\n"
                f"2. **Pre-Workout Fuel:** Eat 1 banana or a small bowl of oats 45 minutes before training for glycogen energy.\n"
                f"3. **Sleep Growth Window:** Muscle protein synthesis peaks during deep slow-wave sleep. Aim for 7.5+ hours of uninterrupted sleep."
            )

        # 4. Topic: Pre/Post Workout Meals
        elif any(k in prompt_lower for k in ["pre workout", "post workout", "before gym", "after workout", "workout meal"]):
            return (
                f"Hello {user_name}, optimal pre and post-workout nutrition:\n\n"
                f"🍌 **Pre-Workout (30–60 mins before):**\n"
                f"Fast-digesting complex carbs with minimal fat:\n"
                f"• 1 medium banana + 5-6 almonds\n"
                f"• 1 slice of whole wheat toast with peanut butter\n"
                f"• Small bowl of curd with oats\n\n"
                f"🍳 **Post-Workout (Within 45 mins after):**\n"
                f"Protein + Carbs to replenish glycogen and repair muscle tissue:\n"
                f"• 2-3 whole eggs / egg bhurji with 1 roti\n"
                f"• 150g paneer with salad\n"
                f"• Greek yogurt with sprouted moong"
            )

        # 5. Topic: Energy / Tiredness / Afternoon Crash
        elif any(k in prompt_lower for k in ["energy", "tired", "slump", "exhausted", "lazy", "fatigue", "drowsy"]):
            return (
                f"Hello {user_name}, analyzing your energy and recovery patterns:\n\n"
                f"⚡ **Why Afternoon Slumps Happen:**\n"
                f"The 2:00 PM - 4:00 PM energy drop is typically caused by three things: a high-refined carb lunch (causing a reactive insulin spike), mild dehydration, or erratic sleep timing.\n\n"
                f"🎯 **Instant Energy Fixes:**\n"
                f"1. Drink 1 large glass of cold water with a pinch of salt or lemon.\n"
                f"2. Stand up and take a 3-minute brisk walk outdoors to let natural light reset your alertness.\n"
                f"3. If having lunch, pair your carbs (roti/rice) with solid protein (dal/paneer/eggs) to flatten glucose spikes."
            )

        # 6. Topic: Sleep & Insomnia
        elif any(k in prompt_lower for k in ["sleep", "insomnia", "bedtime", "wake up"]):
            sleep_sub = next((s for s in score_data.get("subscores", []) if s["name"] == "Sleep"), None)
            slp_val = sleep_sub["score"] if sleep_sub else 72.0
            citation_str = f"Your tracked average sleep duration is {sleep_sub['key_metric'] if sleep_sub else '7.2 hrs'}."
            
            return (
                f"Hello {user_name}, looking closely at your sleep and recovery:\n\n"
                f"🌙 **Sleep Telemetry Evidence:**\n"
                f"• {citation_str}\n"
                f"• Your Sleep pillar is currently **{slp_val}/100**.\n\n"
                f"🧠 **Circadian Rhythm Guidelines (National Sleep Foundation):**\n"
                f"Irregular sleep timing weakens slow-wave deep sleep and disrupts your morning cortisol awakening response.\n\n"
                f"🎯 **Your 3 Actionable Steps:**\n"
                f"1. **Anchor Wake-up Time:** Wake up at the exact same time every morning (within 30 mins, even on weekends).\n"
                f"2. **Screen Wind-down:** Switch phone and laptop to night/amber mode by 10:00 PM; cut blue light 45 mins before bed.\n"
                f"3. **Cool Room:** Keep your sleeping room cool and dark to trigger natural melatonin release."
            )

        # 7. Topic: Nutrition / Meal Ideas / Food
        elif any(k in prompt_lower for k in ["nutrition", "diet", "food", "calorie", "meal", "breakfast", "lunch", "dinner"]):
            return (
                f"Hello {user_name}, reviewing your nutrition guidelines:\n\n"
                f"🥗 **Balanced Meal Blueprint (ICMR-NIN Standards):**\n"
                f"Aim for the **1/2 Plate Rule**:\n"
                f"• **1/2 Plate:** Fresh vegetables, greens, or salad (fiber, micronutrients).\n"
                f"• **1/4 Plate:** High-quality protein (Dal, Paneer, Tofu, Eggs, Greek yogurt).\n"
                f"• **1/4 Plate:** Complex carbohydrates (Whole wheat roti, brown rice, millets).\n\n"
                f"🎯 **Meal Recommendations:**\n"
                f"• **Breakfast:** 2 Besan or Moong dal chilla with mint chutney, or 2 boiled eggs with toast.\n"
                f"• **Lunch:** 2 Roti + 1 bowl Dal Tadka + 100g Paneer/curd + mixed cucumber salad.\n"
                f"• **Dinner:** Light vegetable khichdi or grilled protein with stir-fried greens before 8:30 PM."
            )

        # 8. Topic: Steps & Daily Movement
        elif any(k in prompt_lower for k in ["step", "walk", "activity", "exercise", "workout"]):
            act_sub = next((s for s in score_data.get("subscores", []) if s["name"] == "Activity"), None)
            return (
                f"Hello {user_name}, checking your movement metrics:\n\n"
                f"🏃‍♂️ **Movement Evidence:**\n"
                f"• Activity pillar score: **{act_sub['score'] if act_sub else 78.0}/100**.\n"
                f"• Target: **8,000 to 10,000 steps** and 30 active minutes per day.\n\n"
                f"🧠 **WHO 2020 Physical Guidelines:**\n"
                f"Breaking up prolonged sitting every 60 minutes with 2 minutes of walking lowers blood glucose and improves arterial circulation.\n\n"
                f"🎯 **Your Daily Routine:**\n"
                f"1. Take a 10-minute walk after lunch and after dinner (this alone adds 2,500 steps).\n"
                f"2. Take phone calls while pacing or standing up.\n"
                f"3. Add 2 short 15-minute bodyweight sessions (squats, pushups, planks) during the week."
            )

        # Default Snapshot
        guideline_note = f" (Referencing {guidelines[0]['source']})" if guidelines else ""
        return (
            f"Hello {user_name}! Here is a snapshot of your health performance:\n\n"
            f"🏆 **Overall Health Score:** **{overall}/100** ({score_data.get('status', 'Good')})\n\n"
            f"📈 **Status of Your Pillars:**\n"
            f"• **Sleep:** Good recovery, focus on setting a regular lights-out time.\n"
            f"• **Movement:** Meeting baseline targets, keep building towards 8,000+ daily steps.\n"
            f"• **Nutrition:** Prioritize 25g protein per meal and 2.5L water.{guideline_note}\n\n"
            f"💡 **Coach Advice:** Pick one small win today: drink a fresh glass of water right now and take a 5-minute movement break!"
        )

llm_client = UnifiedLLMClient()
