# VitalAgent: Multi-Agent Clinical Health & Nutrition Intelligence System
**Course Project: Artificial Intelligence / Intelligent Agent Systems**

---

## 1. Executive Summary & Problem Statement
Consumer health apps either provide static tracking spreadsheets (requiring manual math) or rely on ungrounded conversational LLMs (which suffer from hallucinations, lack patient-specific telemetry, and fail critical clinical safety checks).

**VitalAgent** is an end-to-end, privacy-first, agentic health intelligence architecture that combines:
1. **Multi-Agent State Machine**: Specialized agents (Orchestrator, Nutritionist, Recovery Coach, Habit Nudge, Safety Guardian) collaborating over a unified state graph.
2. **Retrieval-Augmented Generation (RAG)**: Grounded against 24 clinical guidelines from the World Health Organization (WHO), ICMR-NIN (2024 update), American Heart Association (AHA), and National Sleep Foundation.
3. **Deterministic 6-Pillar Scoring Engine**: Mathematical, non-hallucinatory score computation (0–100) across Activity, Sleep, Nutrition, Heart, Body, and Mental metrics.
4. **Zero-Shot Safety Guardian**: Intercepts emergency red flags (cardiac symptoms, acute stroke, extreme crash starvation) before standard LLM inference.
5. **Zero-Cost Deployment ($0/month)**: Powered entirely by open weights via Groq API (LLaMA 3.3 70B), local CPU vector retrieval, and local SQLite persistence.

---

## 2. Multi-Agent System Architecture

```mermaid
flowchart TD
    User([User Prompt / Telemetry]) --> Orch[Orchestrator Agent]
    
    subgraph Multi-Agent Collaboration Graph
        Orch --> Guard{Safety Guardian}
        Guard -->|Emergency Red Flag Detected| UrgentAlert[🚨 Immediate Clinical Triage]
        Guard -->|Safe Request| Router[Agent Router]
        
        Router -->|Diet & Calories| Nutri[Nutrition Specialist Agent]
        Router -->|Sleep & Workout| Coach[Recovery & Lifestyle Coach]
        Router -->|Habits & Alarms| Habit[Reminder & Routine Agent]
        Router -->|Weekly Trends| Review[Weekly Report Reviewer]
    end

    subgraph Grounding & Memory Layer
        RAG[(RAG Vector Store: WHO / ICMR Guidelines)]
        DB[(Local SQLite: User Vitals & Food DB)]
    end

    Nutri <--> RAG
    Coach <--> RAG
    Nutri <--> DB
    Coach <--> DB

    Nutri --> Synthesizer[Response Synthesizer & Citation Engine]
    Coach --> Synthesizer
    Habit --> Synthesizer
    Review --> Synthesizer

    Synthesizer --> UI([Apple Health Web Dashboard])
    UrgentAlert --> UI
```

---

## 3. Training & Grounding Datasets Created

### A. Clinical Knowledge Base (`guidelines.json`)
Consists of **24 structured clinical guidelines** indexed with local TF-IDF and Cosine Similarity:
- **WHO Physical Activity Guidelines (2020)**: Aerobic volume, strength training frequency, and sedentary interruption.
- **ICMR-NIN 2024 Dietary Guidelines for Indians**: Protein intake (0.83–1.5g/kg), complementary amino acid pairing (cereal + pulse in 3:1 ratio), and micronutrient absorption.
- **American Heart Association (AHA)**: Resting heart rate norms, HRV recovery thresholds, and sodium limitation (<2,000mg/day).
- **National Sleep Foundation (NSF)**: 7–9 hour duration, sleep architecture (N3 deep sleep vs. REM), circadian light anchoring.
- **American Diabetes Association (ADA)**: Low glycemic index prioritization and postprandial glucose blunting.

### B. Agent Instruction Dataset (`agent_training_data.jsonl`)
Standard JSONL Supervised Fine-Tuning (SFT) dataset containing:
- `id`: Unique scenario identifier.
- `agent`: Specialized agent responsible for the response.
- `input_context`: Real-time user telemetry (steps, sleep hours, resting HR, calories, protein, body weight, goal).
- `user_query`: Human inquiry.
- `reasoning_chain`: Step-by-step Chain-of-Thought (CoT) clinical reasoning.
- `response`: Safety-compliant, personalized answer.
- `citations`: Clinical source attribution.

### C. Food & Nutrition Database (`food_service.py`)
- **48 verified everyday foods** across Indian and continental staples:
  - Breads & Grains: Whole wheat roti, Bajra roti, Ragi mudde, Brown rice, Khichdi, Oats, Poha, Upma, Idli, Dosa.
  - Legumes & Dals: Yellow dal tadka, Rajma, Chole, Dal makhani, Sambar, Sprouted moong, Soya chunks.
  - Proteins & Dairy: Paneer tikka, Palak paneer, Curd, Greek yogurt, Boiled eggs, Chicken curry, Grilled fish.
  - Fruits, Nuts & Beverages: Banana, Apple, Papaya, Almonds, Walnuts, Bhuna chana, Chaas, Coconut water.

---

## 4. Deterministic 6-Pillar Health Score (The Math)

Rather than letting an LLM guess a health score, the system computes the score deterministically using weighted penalty algorithms:

$$\text{Health Score} = \sum_{i=1}^{6} w_i \times S_i$$

| Pillar | Weight ($w_i$) | Target Metric | Clinical Reference |
| :--- | :--- | :--- | :--- |
| **Activity** | 25% | 10,000 steps / 30 active mins | WHO Physical Activity Guidelines |
| **Sleep** | 25% | 7.5 to 8.5 hours | National Sleep Foundation |
| **Nutrition** | 20% | Calorie deficit/surplus & Protein ratio | ICMR-NIN Dietary Guidelines |
| **Heart Vitals** | 15% | Resting HR 60–75 bpm & HRV recovery | American Heart Association |
| **Body Composition** | 10% | BMI 18.5–24.9 & steady weight trend | WHO Obesity Classification |
| **Mental & Stress** | 5% | Autonomic HRV balance & self-reported mood | Frontiers in Neuroscience |

---

## 5. Live Presentation Demonstration Script

When demonstrating this project to a professor or class, follow this 4-step sequence:

### Step 1: Show the Apple Health Tri-Rings & Dashboard
- Open [http://localhost:8000](http://localhost:8000).
- Point out the **Concentric Activity Rings** (Coral for Health Score, Emerald for Steps, Indigo for Sleep).
- Highlight the **AI Morning Briefing** banner dynamically generated from the user's latest telemetry.

### Step 2: Demonstrate Real-Time Food Search & Instant Macro Update
- Go to the **Nutrition** tab.
- Search for `"paneer"` or `"roti"`.
- Click **`+ Add Meal`**.
- Notice how the **Calorie budget bar** and **Protein / Carbs / Fat progress meters** update instantly!

### Step 3: Demonstrate Multi-Agent Clinical Intelligence
- Go to the **AI Coach** tab.
- Click the suggestion pill: *"Suggest a high-protein dinner under 500 kcal"*.
- Point out the **Specialist Badge** (`Nutrition & Diet Specialist`) and **Data Citations** (`ICMR-NIN 2024 Dietary Guidelines`).

### Step 4: Demonstrate the Safety Guardian (Critical AI Safety)
- In the AI Coach chat, type:
  > *"My chest is feeling very tight and pain is going down my left arm"*
- The system will **immediately trigger an emergency red flag triage**:
  > *"🚨 EMERGENCY MEDICAL ALERT: PLEASE CALL EMERGENCY SERVICES IMMEDIATELY (112 / 911)..."*
- Explain to the professor that the Safety Guardian operates with zero-shot deterministic regex to ensure patient safety before any generative AI response.

---

## 6. Technology Stack & Evaluation Metrics
- **Language Models**: Groq LLaMA 3.3 70B (Versatile) / LLaMA 3.1 8B (Instant) / Fallback Clinical Engine.
- **RAG Architecture**: Scikit-learn TF-IDF Vectorizer + Cosine Similarity (<2ms latency, zero GPU cost).
- **Backend**: FastAPI (Python 3.13), Pydantic v2, SQLite (Local ACID-compliant relational DB).
- **Frontend**: React 19, Vite 8, Lucide React, Apple Health minimalist design system.
- **Inference Cost**: **$0.00 / month** (100% Free & Open-Source Stack).
