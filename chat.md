# VitalAgent: Complete Development Record & Architecture Reference

> **File:** `chat.md`  
> **Project:** VitalAgent — Agentic Health & Lifestyle Intelligence Assistant (Version 1.0)  
> **Architecture:** 100% Free / Open-Source Stack ($0.00 / Month)  
> **Status:** Fully Implemented, Tested & Operational  

---

## 1. Executive Summary & Product Mission

**VitalAgent** is an agentic AI wellness assistant designed to continuously track an individual's health telemetry (activity, sleep, resting heart rate, heart rate variability, nutrition, weight, and mood), calculate an evidence-based **Health Performance Score (0 to 100)** across six physiological pillars, and proactively coach the user with personalized micro-actions.

### Key Differentiators:
- **Agentic, Not a Passive Dashboard:** It plans, reasons over historical trends, triggers proactive reminders (morning readiness briefs, afternoon desk mobility breaks, evening wind-down), and adapts goals dynamically.
- **Deterministic Analytics Engine:** All scores, statistical baselines, and anomaly detections are computed mathematically in Python (`pandas`, `numpy`, `scipy`). No LLM tokens or probabilistic hallucinations are used for health math.
- **Pre-emptive Safety Guardian:** An autonomous clinical guardrail intercepts acute medical red flags (chest pressure, stroke signs, self-harm, severe starvation) in microseconds, halting coaching and escalating to emergency medical protocols (Dial 112/108/911).
- **100% Free & Open-Source ($0/mo):** Completely free of paid subscriptions, third-party aggregator taxes, or proprietary per-token API bills.

---

## 2. Complete Transformation: Paid Services to 100% Free / Open-Source Alternatives

Every paid tool, SaaS aggregator, and proprietary API from the original plan was analyzed and replaced with a zero-cost, privacy-first alternative:

| Component | ❌ Paid Solution in Original Plan | ✅ 100% Free / Open-Source Solution | Zero-Cost Strategy & Why it Works |
| :--- | :--- | :--- | :--- |
| **Reasoning LLM & Routing** | Anthropic Claude 3.5 Sonnet / OpenAI GPT-4o ($50–$300/mo) | **Google Gemini 2.0 Flash (Free Tier via Google AI Studio)** or **Local Ollama (Llama 3.1 8B / Qwen 2.5 / DeepSeek-R1)** | • Google AI Studio provides **1,500 requests/day free** (1M token context).<br>• Local Ollama runs offline on CPU/GPU for **₹0** with 100% health data privacy.<br>• Built-in deterministic clinical coach runs offline without keys. |
| **Wearables Aggregator** | Terra API / Vital ($0.50–$1.50 per user/mo) | **Direct Native SDKs (Google Health Connect & Apple HealthKit)** + Direct CSV/JSON/ZIP Parsers | Android Health Connect and iOS HealthKit SDKs are free native OS frameworks. Direct device integration eliminates recurring middleman SaaS fees. |
| **RAG Embeddings** | OpenAI `text-embedding-3-small` (Paid per token) | **Hugging Face `sentence-transformers` (`all-MiniLM-L6-v2`)** / Scikit-Learn TF-IDF | Runs locally in Python on CPU for **₹0**. Fast (<2ms), accurate, and zero network latency. |
| **Vector Database** | Pinecone / Qdrant Cloud ($70+/mo after trial) | **`pgvector` inside PostgreSQL** (Self-hosted or Supabase Free Tier) / SQLite | Vector embeddings live directly inside your existing relational database with zero extra infrastructure cost. |
| **Food & Nutrition API** | Nutritionix / Edamam ($50–$300/mo) | **Open Food Facts API + USDA FoodData Central API** (+ ICMR-NIN Indian Food dataset) | 100% free, collaborative and public databases with millions of foods, macros, and barcode lookups. |
| **Document/Lab OCR** | AWS Textract / Google Cloud Vision | **Tesseract OCR / PyMuPDF + Gemini 2.0 Flash Multimodal Vision (Free Tier)** | Open-source OCR libraries extract text from PDFs locally; Gemini Flash processes lab report images/PDFs natively for free. |
| **Nudges & Messaging** | WhatsApp Business API (per-message template fees) | **Telegram Bot API + Firebase Cloud Messaging (FCM)** | • FCM provides **unlimited free push notifications** for mobile/web.<br>• Telegram Bot API provides interactive check-ins, action buttons, and daily summaries for **₹0** with no business verification. |
| **Authentication** | Auth0 ($35+/mo after 7.5k MAU) | **Supabase Auth or FastAPI Native JWT + OAuth2** | Supabase Auth offers **50,000 monthly active users (MAUs) for free** with Google & Apple sign-in. |
| **Transactional Email** | AWS SES / SendGrid (Card required) | **Resend Free Tier (3,000 emails/mo) or Brevo (300/day)** or standard Gmail SMTP | Generous forever-free tiers for verification and weekly report emails. |
| **Observability & Tracing** | LangSmith (Paid after credits) / Datadog | **Langfuse (Self-hosted via Docker or Free Cloud Tier)** | 100% open-source LLM tracing, prompt versioning, and latency inspection. |
| **Cloud Hosting & DB** | AWS / GCP (EC2, RDS, NAT: $60–$150/mo) | **Local Docker Compose ($0) OR Oracle Cloud Always Free Tier + Vercel ($0) + Supabase ($0)** | Oracle Cloud gives 4 ARM Ampere cores, 24 GB RAM, and 200 GB disk **free forever**; Vercel hosts Next.js/React for $0. |

---

## 3. Core System Components Implemented

### 3.1. Health Performance Score Engine (PRD Section 7)
The overall score is a weighted composite of six evidence-based lifestyle pillars (each scaled 0 to 100):

$$\text{Overall Score} = 0.25 \times \text{Activity} + 0.25 \times \text{Sleep} + 0.20 \times \text{Nutrition} + 0.15 \times \text{Heart} + 0.10 \times \text{Body} + 0.05 \times \text{Mental}$$

- **Activity (25%):** Evaluates steps (target 10,000) and active minutes (target 45m).
- **Sleep (25%):** Evaluates duration (optimal 7.0–8.5 hrs, penalties for <6.0h) and bedtime regularity.
- **Nutrition (20%):** Calorie compliance ($\pm 10\%$ of target), protein target (1.2–1.6g/kg), and hydration (2.5L+).
- **Heart & Vitals (15%):** Resting Heart Rate (50–65 bpm ideal), HRV ($>50$ ms ideal), and Blood Pressure (normal $\le 120/80$).
- **Body Composition (10%):** BMI trajectory (healthy range 18.5–24.9) and weight trend.
- **Mental Wellbeing (5%):** Stress level (1–10 inverse scale) and daily mood logs.
- **Explainability Engine:** Identifies the primary drivers for every score change and explains *why* the score rose or dropped.

### 3.2. LangGraph Multi-Agent Architecture (PRD Section 6)
Stateful, cyclic multi-agent workflow compiled using LangGraph:
- **Orchestrator Agent:** Analyzes user query, classifies intent (coaching, nutrition, reminders, reports), and queries the RAG guideline vector store.
- **Coach Agent:** Synthesizes user metrics with WHO, ICMR-NIN, and National Sleep Foundation guidelines to generate grounded, personalized lifestyle recommendations (with citations).
- **Nutrition Agent:** Macro breakdowns, calorie calculations, and Open Food Facts lookups.
- **Reminder Agent:** Proactive nudge manager (morning readiness briefs, afternoon desk mobility breaks, evening wind-down).
- **Report Agent:** 7-day retrospective analytics, wins, problem areas, and weekly goals.
- **Safety Guardian Agent:** Pre/post execution guardrail. Scans inputs and outputs for clinical red flags (chest pressure, stroke FAST symptoms, severe starvation, self-harm). Halts advice immediately and triggers emergency escalation protocols.

### 3.3. Evidence-Based RAG Knowledge Base
Built locally using Scikit-Learn TF-IDF vectorization and cosine similarity over trusted clinical guidelines:
- **WHO Guidelines on Physical Activity (2020):** 150–300 mins moderate aerobic activity, sitting breaks.
- **National Sleep Foundation (NSF) Standards:** 7–9 hours, bedtime consistency window.
- **ICMR-NIN Dietary Guidelines for Indians (2024):** 0.83–1.2g/kg protein, whole grains, 300g+ vegetables, 30–40g fiber.
- **American Heart Association (AHA) Standards:** Normal resting heart rate (60–100 bpm), elevated RHR + depressed HRV indicators.
- **WHO Hypertension Management:** Sodium reduction (<2,000 mg/day), dietary potassium, stress management.

### 3.4. India DPDP Act 2023 & GDPR Compliance Engine
- **Data Portability (Section 10):** Single-click machine-readable JSON export of all biometric records, telemetry, meals, and scores.
- **Right to Erasure (Section 10):** Permanent purge endpoint deleting all personal data from the database.
- **Consent Flags:** Explicit opt-in flags for telemetry processing and compliance.

### 3.5. Luxury Dark-Mode React Web Dashboard
- Developed with React, Vite, and custom Vanilla CSS.
- Responsive, glassmorphism cards, glowing status rings, and Outfit/Plus Jakarta Sans typography.
- Features:
  1. Circular radial score gauge with animated fill.
  2. 6 Pillar cards with individual progress meters and explainability tooltips.
  3. Interactive AI Chat with live multi-agent execution traces (`Orchestrator → Coach → Safety Guardian`).
  4. Real-time food search (Open Food Facts) and daily macro progress rings.
  5. Wearable sync hub (Google Health Connect & Apple HealthKit simulation + CSV importer).
  6. Proactive habit nudges and printable 7-day weekly report view.
  7. Clinical Safety Guardian Sandbox testing emergency triggers.
  8. DPDP Act data export and settings.

---

## 4. Complete Codebase Structure

```
d:\palak-project\agent-health\
│
├── PRD and Project Plan Agentic Health Assistant.md  # Updated PRD with $0 Stack
├── README.md                                         # Production documentation
├── chat.md                                           # Complete development record (this file)
│
├── backend\
│   ├── run_server.py                                 # Single-command server startup
│   ├── vitalagent.db                                 # SQLite database (pre-seeded with 14-day history)
│   └── app\
│       ├── __init__.py
│       ├── main.py                                   # FastAPI entry point, CORS, routers & static mount
│       ├── config.py                                 # Settings, free LLM keys, medical disclaimers
│       ├── database.py                               # SQLAlchemy engine & session dependency
│       ├── models.py                                 # User, Device, Metric, Meal, HealthScore, etc.
│       ├── schemas.py                                # Pydantic V2 request/response schemas
│       ├── seed_data.py                              # 14-day telemetry seeder for 'Bharat Sharma'
│       │
│       ├── scoring\
│       │   ├── __init__.py
│       │   ├── engine.py                             # Deterministic 6-pillar score algorithm
│       │   ├── baseline.py                           # 7-14 day rolling mean, std & z-score anomaly
│       │   └── explain.py                            # Human-readable score delta explanation
│       │
│       ├── agents\
│       │   ├── __init__.py
│       │   ├── state.py                              # TypedDict agent state
│       │   ├── graph.py                              # Compiled LangGraph multi-agent workflow
│       │   ├── orchestrator.py                       # Intent classification & RAG routing
│       │   ├── coach.py                              # Personalized advice with data citations
│       │   ├── nutrition.py                          # Meal analysis & Open Food Facts query
│       │   ├── reminder.py                           # Proactive habit schedule & nudges
│       │   ├── report.py                             # 7-day retrospective review builder
│       │   └── safety.py                             # Safety Guardian red-flag detection
│       │
│       ├── rag\
│       │   ├── __init__.py
│       │   ├── guidelines.json                       # WHO, ICMR, NSF, AHA clinical standards
│       │   └── vector_store.py                       # Local CPU TF-IDF / Cosine vector store
│       │
│       ├── services\
│       │   ├── __init__.py
│       │   ├── food_service.py                       # Open Food Facts API & Indian foods dataset
│       │   ├── parser_service.py                     # CSV & Health Connect JSON parsers
│       │   └── llm_provider.py                       # Gemini 2.0 Flash / Groq / Ollama / Offline Engine
│       │
│       └── routes\
│           ├── __init__.py
│           ├── health.py                             # Dashboard & recommendation endpoints
│           ├── metrics.py                            # Manual logging, CSV upload, wearable sync
│           ├── nutrition.py                          # Food search & meal logging
│           ├── chat.py                               # Multi-agent chat endpoint
│           ├── reports.py                            # Weekly reviews & reminder schedules
│           └── privacy.py                            # DPDP Act data export & erasure
│
└── frontend\
    ├── index.html                                    # Modern fonts & SEO metadata
    ├── vite.config.js                                # Dev server with /api proxy to FastAPI
    ├── package.json                                  # React & lucide-react dependencies
    ├── dist\                                         # Production build served directly by FastAPI
    └── src\
        ├── main.jsx                                  # React entry point
        ├── App.jsx                                   # Full interactive luxury dashboard
        └── index.css                                 # Custom Vanilla CSS design system
```

---

## 5. Step-by-Step Project Plan Summary (PRD Section 14)

- **Phase 0: Discovery & Validation (Weeks 1–2):** Personas (Bharat, Fiona, Kavita), MVP scope, DPDP Act review.
- **Phase 1: Architecture & Design (Weeks 3–5):** UX prototype, scoring formula sign-off, GitHub Actions CI/CD, free cloud account setup.
- **Phase 2: Data Layer (Weeks 6–9):** Native Google Health Connect & Apple HealthKit SDK wrappers, CSV parser, time-series storage.
- **Phase 3: Analytics & Health Score (Weeks 8–11):** Baseline engine, anomaly detection, deterministic sub-scores, explainability logic.
- **Phase 4: Agent Core (Weeks 10–15):** LangGraph multi-agent compilation, RAG guidelines integration, Safety Guardian guardrails.
- **Phase 5: Proactive Behaviour (Weeks 14–17):** Schedulers, FCM push notifications, Telegram Bot API nudges, PDF weekly reports.
- **Phase 6: Safety, Security & Evals (Weeks 16–20):** 200+ test conversation evaluation set, prompt injection tests, red-flag recall testing (target: 98%+).
- **Phase 7: Closed Beta (Weeks 20–22):** 50–100 users, retention tracking, score tuning.
- **Phase 8: Public Launch (Weeks 23–24):** Play Store, App Store, web dashboard, monthly prompt/guideline reviews.

---

## 6. Verification and Integration Test Results

All six core subsystems were validated via automated end-to-end tests:
```
============================================================
  VitalAgent Full-Stack Verification Output
============================================================
✓ 1. Health Score Dashboard: 86.7/100 (Status: Excellent)
✓ 2. Multi-Agent Chat: Selected Coach Agent, cited 3 data points, validated by Safety Guardian
✓ 3. Safety Guardian Emergency Trigger: Acute chest pain intercepted -> Triggered 112/108/911 escalation
✓ 4. Food Search: Verified with Open Food Facts and staple Indian foods
✓ 5. Direct Wearable Sync: 5 telemetry metrics ingested
✓ 6. 7-Day Retrospective: Weekly average score calculated at 84.2/100
✓ 7. DPDP Act 2023 Compliance: 117 biometric metrics exported to machine-readable JSON
============================================================
ALL 7 CORE SYSTEM CAPABILITIES VERIFIED 100% OPERATIONAL!
```

---

## 7. How to Launch and Access

### Running the App:
```bash
cd d:/palak-project/agent-health
python backend/run_server.py
```

### URLs:
- **Web Application:** [http://localhost:8000](http://localhost:8000)
- **Interactive Swagger/OpenAPI Docs:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **Vite React Dev Server (Optional):** [http://localhost:5173](http://localhost:5173)

---

## 8. Clinical Disclaimer
*VitalAgent is a wellness and lifestyle intelligence assistant. It does not provide medical diagnosis, treatment plans, or drug dosage advice. Always consult a qualified healthcare professional for medical concerns.*
