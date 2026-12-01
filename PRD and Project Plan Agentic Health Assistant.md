# PRD and Project Plan: Agentic Health Assistant

*Working name: VitalAgent. Version 1.0. A product requirements document plus an end-to-end build plan.*

## 1. Overview

VitalAgent is an AI agent that continuously tracks a person's health data (activity, sleep, heart rate, nutrition, weight, mood, and optionally lab reports), calculates an overall health performance score, explains what is going well or badly, and proactively coaches the user with small, personalised actions to improve.

Unlike a normal dashboard app, it is **agentic**: it plans, uses tools, remembers the user, acts on its own (reminders, weekly reviews, goal adjustments), and knows when to stop and tell the user to see a doctor.

**Important:** VitalAgent is a wellness and lifestyle assistant. It does not diagnose disease or prescribe medicine. This must be clear in the product, the legal terms and the agent's behaviour.

## 2. Problem Statement

- People own wearables and apps but data is scattered across Google Fit, Apple Health, Fitbit, food apps and paper lab reports.
- Dashboards show numbers but do not say *what it means* or *what to do next*.
- Generic advice ignores the person's age, goals, routine, food habits and conditions.
- Most people drop health apps within weeks because there is no timely, personal nudge.

## 3. Goals and Non-Goals

**Goals**

1. Combine all health data of a user in one place.
2. Give one understandable **Health Performance Score** (0 to 100) with sub-scores.
3. Give personalised, safe, explainable recommendations.
4. Act proactively: daily nudges, weekly reports, goal adaptation.
5. Detect risky patterns and escalate to professional help.

**Non-Goals (v1)**

- Medical diagnosis, treatment plans or drug dosage advice.
- Replacing doctors, or integration with hospital EHR systems.
- Insurance or billing features.

## 4. Target Users

| Persona | Description | Main need |
| --- | --- | --- |
| Fitness Fiona | 22 to 35, uses a smartwatch | Better performance, sleep and recovery |
| Busy Bharat | 30 to 50, desk job, irregular routine | Simple habits, weight and stress control |
| Careful Kavita | 45+, mild lifestyle risks (BP, sugar) | Tracking, reminders, report summaries |
| Caregiver | Looks after parents | Shared view and alerts |

## 5. Core Features

### 5.1 MVP (must have)

1. **Onboarding profile:** age, sex, height, weight, goals, diet type, activity level, known conditions, allergies, consent.
2. **Data input:** manual logs, CSV or file upload, and wearable sync (Google Health Connect, Apple HealthKit).
3. **Health Score engine:** daily and weekly score with sub-scores for activity, sleep, nutrition, heart health, body metrics and mental wellbeing.
4. **Chat assistant:** ask questions such as "Why was my sleep bad this week?" and get answers grounded in the user's own data.
5. **Insights and recommendations:** top 3 actions per week, each with the reason shown.
6. **Proactive nudges:** reminders for water, walking, sleep time, medicine reminders set by the user.
7. **Weekly report:** summary, trend charts, wins, problem areas, next week's plan.
8. **Safety layer:** red-flag detection and a medical disclaimer.

### 5.2 Phase 2

- Food photo logging with calorie estimation.
- Lab report (PDF) reading and plain-language explanation.
- Voice interaction and multilingual support (English, Hindi, Gujarati).
- Family and caregiver sharing.
- Gamification: streaks, badges, challenges.

### 5.3 Phase 3

- Predictive risk trends (for example, declining recovery, rising resting heart rate).
- Doctor-share report (PDF) and appointment reminders.
- On-device or private-model option for sensitive data.

## 6. Agent Design

A **multi-agent system** with one orchestrator coordinating specialist agents.

| Agent | Responsibility | Tools it uses |
| --- | --- | --- |
| Orchestrator (Planner) | Understands the request or trigger, decides which agents run, merges answers | Agent router, memory |
| Data Ingestion Agent | Pulls, cleans, validates and normalises data from sources | Wearable APIs, file parsers, DB |
| Analysis Agent | Computes trends, anomalies, correlations and the Health Score | Python analytics, SQL, time-series functions |
| Coach Agent | Creates personalised recommendations and plans | Knowledge base (RAG), user memory |
| Nutrition Agent | Meal analysis, calories, macros, diet suggestions | Free Food APIs (Open Food Facts, USDA FoodData Central), free multimodal vision (Gemini 2.0 Flash free tier / local Qwen2-VL) |
| Reminder / Action Agent | Schedules nudges, updates goals, sends notifications | Scheduler, FCM (unlimited free push), Telegram Bot API (100% free), free email (Resend free tier / SMTP) |
| Safety Guardian Agent | Checks every output for medical risk, unsafe advice and red flags | Rules engine, classifier, escalation flow |
| Report Agent | Builds weekly and monthly reports | Chart library, PDF generator |

**Agent loop:** Trigger (user message or schedule) → Orchestrator plans → specialist agents call tools → Safety Guardian reviews → response or action → memory updated.

**Memory**

- *Short-term:* current conversation.
- *Long-term:* profile, goals, preferences, past advice and what worked (vector store plus relational DB).

**Human-in-the-loop:** any risky finding (for example, persistently high resting heart rate, extremely low calorie intake, chest pain mention) stops normal coaching and recommends consulting a doctor or emergency services.

## 7. Health Score Definition (v1)

Overall score = weighted sum of sub-scores, each 0 to 100, compared against the user's own baseline and evidence-based guideline ranges.

| Sub-score | Weight | Example inputs |
| --- | --- | --- |
| Activity | 25% | Steps, active minutes, workouts |
| Sleep | 25% | Duration, consistency, sleep stages, bedtime regularity |
| Nutrition | 20% | Calories, protein, hydration, meal regularity |
| Heart and vitals | 15% | Resting heart rate, HRV, BP, SpO2 |
| Body composition | 10% | BMI trend, weight trend, waist |
| Mental wellbeing | 5% | Mood logs, stress, screen time |

The weights should be configurable per goal (for example, weight loss raises the nutrition weight). Every score must show *why* it changed (explainability). Have the scoring rules reviewed by a qualified doctor or dietitian before launch.

## 8. Key User Flows

1. **Onboard:** sign up → consent → profile → connect wearable → first baseline score within 7 days.
2. **Daily:** data syncs → morning summary and one nudge → user logs meals or mood → evening check-in.
3. **Ask:** user asks a question → agent fetches data → analyses → answers with evidence from the user's data.
4. **Weekly review:** agent generates report → proposes next week's goals → user accepts or edits.
5. **Alert:** abnormal pattern → Safety Guardian triggers → user is advised to seek professional care.

## 9. Functional Requirements (summary)

- FR1: Users can create an account, a profile and manage consent.
- FR2: The system ingests data from at least one wearable source plus manual entry.
- FR3: The system computes and stores a daily Health Score with sub-scores.
- FR4: The chat agent answers using the user's own data and cites which data it used.
- FR5: The system sends scheduled and event-based notifications.
- FR6: The system produces weekly reports in the app and as PDF.
- FR7: Every AI response passes through the safety check before reaching the user.
- FR8: Users can export or delete all their data at any time.

## 10. Non-Functional Requirements

- **Performance:** chat reply in under 5 seconds for normal queries; data sync in the background.
- **Reliability:** 99.5% uptime target for the MVP.
- **Security:** end-to-end encryption in transit (TLS), encryption at rest, role-based access, audit logs.
- **Privacy and compliance:** India DPDP Act 2023 compliance, and GDPR/HIPAA readiness if you serve those regions. Explicit consent, data minimisation, right to delete.
- **Accuracy and safety:** measured hallucination rate, red-flag recall close to 100% on a test set.
- **Scalability:** designed for 10,000 users in the MVP stage, horizontal scaling later.
- **Accessibility:** simple language, large fonts option, multilingual.

## 11. Technology Stack

| Layer | 100% Free / Open-Source Choice | Free Strategy & Zero-Cost Notes |
| --- | --- | --- |
| Mobile app | Flutter or React Native | 100% open-source framework, direct native access to Google Health Connect & Apple HealthKit SDKs (zero aggregator fees). |
| Web dashboard | Next.js (React) + Vanilla CSS / Tailwind | Free & open-source; deployed for $0 on Vercel or Cloudflare Pages free tier. |
| Backend API | Python with FastAPI | Fast, async, native OpenAPI docs, best ecosystem for AI/data. 100% free. |
| Agent framework | LangGraph | 100% open-source stateful orchestration, multi-agent cyclic graph control. |
| LLM (Reasoning & Orchestration) | **Primary Free Tier:** Google Gemini 2.0 Flash / 1.5 Flash (via Google AI Studio Free Tier — 15 RPM, 1M TPM, 1,500 requests/day, $0)<br>**Local Private FOSS:** Ollama running Llama 3.3 70B / Llama 3.1 8B or Qwen 2.5 7B/14B (100% free, runs locally/offline, zero token fees, HIPAA/data privacy friendly)<br>**Alternative Free Cloud:** Groq Cloud Free Tier (ultra-fast Llama 3.3 70B inference). | Replaces paid Claude/OpenAI APIs. Hybrid setup: Free cloud API during development + local Ollama for zero-cost, private offline inference. |
| RAG & Embeddings | **Embeddings:** Hugging Face `sentence-transformers` (`all-MiniLM-L6-v2` or `bge-small-en-v1.5`) or `nomic-embed-text` via Ollama.<br>**Vector DB:** `pgvector` extension inside PostgreSQL or local ChromaDB. | 100% free, runs locally in Python on CPU/GPU. Zero API embedding fees; no separate paid Pinecone/Weaviate bill. |
| Database | PostgreSQL + TimescaleDB extension | 100% open-source time-series storage. Run locally in Docker ($0) or hosted on Supabase Free Tier (500 MB DB + pgvector + Auth included for $0). |
| Cache & Queue | Redis + Celery (or lightweight APScheduler / RQ) | 100% free open-source; run via local Docker container or Upstash Redis free tier (10,000 requests/day free). |
| Analytics | pandas, NumPy, SciPy, scikit-learn, statsmodels | 100% free open-source Python data stack; deterministic score calculation runs in code (zero LLM token waste). |
| Document & Vision (Lab/Food) | **OCR:** Tesseract OCR / EasyOCR / PyMuPDF (open-source).<br>**Multimodal Vision:** Google Gemini 2.0 Flash free tier (native image & PDF parsing) or local `qwen2-vl` / `llama3.2-vision` via Ollama. | 100% free. Parses PDF lab reports and food photos without paid Google Cloud Vision, AWS Textract, or GPT-4o charges. |
| Food Database | Open Food Facts API & USDA FoodData Central API (+ ICMR-NIN Indian Food dataset) | 100% free, open public APIs for nutrition, macros, and barcode lookups. Eliminates paid APIs (Nutritionix/Edamam). |
| Notifications & Nudges | **Push:** Firebase Cloud Messaging (FCM — 100% free unlimited push).<br>**Instant Nudges & Chat:** Telegram Bot API (100% free, unlimited interactive messages & daily briefs, zero business fees).<br>**Email:** Resend Free Tier (3,000 emails/mo) or Brevo (300/day) or standard Gmail SMTP. | Completely replaces paid WhatsApp Business API conversation fees and AWS SES setup. |
| Auth & User Management | FastAPI native JWT + OAuth2 (direct Google/Apple Sign-In) OR Supabase Auth (Free tier: 50,000 Monthly Active Users). | Eliminates paid Auth0 subscription limits. 100% free. |
| Wearables Integration | Direct Google Health Connect SDK (Android) + Apple HealthKit SDK (iOS) + Direct Fitbit Web API + Manual CSV/JSON/ZIP export parsers. | Direct native device SDKs. Completely eliminates expensive aggregators like Terra API ($0.50–$1.00/user/mo). |
| Infrastructure & Hosting | **Local/Homelab:** Docker & Docker Compose (100% Free).<br>**Free Cloud Deployment:**<br>- Web frontend: Vercel / Cloudflare Pages ($0)<br>- Backend API: Render / Fly.io / Koyeb Free Tier ($0)<br>- Database: Supabase Free Tier ($0)<br>- Full-stack VM: Oracle Cloud Always Free Tier (4 ARM OCPUs, 24 GB RAM, 200 GB NVMe — runs entire backend, DB, and local LLMs for $0 forever). | Replaces paid AWS/GCP bills. Complete development and MVP hosting for $0/month. |
| Observability & Tracing | Langfuse (Self-hosted via Docker or Generous Free Cloud Tier: 50,000 traces/mo) + Prometheus & Grafana (Open Source). | 100% free alternative to paid LangSmith tiers and Datadog. |
| Security & Secrets | Python `cryptography` (AES-256-GCM / Fernet) for field-level health record encryption + Cloudflare Free Tier (SSL, DDoS, basic WAF) + `.env` secrets. | Replaces paid Cloud KMS and enterprise HashiCorp Vault. |

## 12. High-Level Architecture

1. **Clients** (mobile and web) call the **API Gateway**.
2. **FastAPI services** handle auth, profile, data, chat and reports.
3. **Ingestion workers** pull wearable data and write to **PostgreSQL/Timescale**.
4. The **Agent service** (LangGraph) holds the orchestrator and specialist agents, with access to the DB, vector store and tools.
5. The **Safety Guardian** sits between the agents and the user.
6. The **Scheduler** triggers daily, weekly and event-based agent runs.
7. **Observability and audit** capture each decision for debugging and compliance.

## 13. Core Data Model (simplified)

- **users** (id, profile, goals, consents)
- **devices** (user\_id, source, tokens, last\_sync)
- **metrics** (user\_id, type, value, unit, timestamp, source)
- **meals** (user\_id, items, calories, macros, timestamp)
- **scores** (user\_id, date, overall, sub-scores, explanation)
- **recommendations** (user\_id, text, reason, status, outcome)
- **conversations / messages** (user\_id, role, content, tool calls)
- **alerts** (user\_id, type, severity, action\_taken)
- **memory\_embeddings** (user\_id, content, vector)

## 14. Step-by-Step Project Plan

Total estimate: about 24 weeks to a public beta with a team of 4 to 6 people. A solo builder should expect roughly double the time and should skip Phase 2 features in the first release.

### Phase 0: Discovery and Validation (Weeks 1 to 2)

1. Interview 15 to 20 target users and 2 to 3 health professionals.
2. Finalise the problem, personas and MVP scope.
3. Study competitors (Fitbit, Whoop, Oura, HealthifyMe, Ultrahuman, Apple Health).
4. Review legal needs: DPDP Act, consent flows, disclaimers, medical-device classification risk.
5. **Output:** signed-off PRD, risk list, success metrics.

### Phase 1: Design and Foundations (Weeks 3 to 5)

1. UX flows and wireframes, then a clickable prototype in Figma.
2. Define the Health Score formula with a doctor or dietitian.
3. Set up the repo, CI/CD (GitHub Actions free tier), Docker Compose environment, and free cloud accounts (Google AI Studio, Supabase free tier, Vercel).
4. Design the database schema with pgvector and API contracts (FastAPI OpenAPI).
5. Set up free LLM inference: configure Google AI Studio Gemini 2.0 Flash API key (free tier) for cloud dev and local Ollama (Llama 3.1 / Qwen 2.5) for private offline runs with LangGraph.
6. **Output:** design system, architecture document, working skeleton project.

### Phase 2: Data Layer (Weeks 6 to 9)

1. Build authentication, profile and consent management.
2. Build manual logging screens and APIs.
3. Integrate native Google Health Connect SDK (Android) and Apple HealthKit SDK (iOS), plus direct CSV/JSON export parsers (zero paid aggregator fees).
4. Build ingestion pipelines with validation, deduplication, and unit normalisation using pandas.
5. Create the time-series storage and a basic dashboard.
6. **Output:** reliable data flowing from real devices into the database.

### Phase 3: Analytics and Health Score (Weeks 8 to 11)

1. Implement baseline calculation per user.
2. Implement sub-score functions and the overall score.
3. Add trend, anomaly and streak detection.
4. Add score explanations ("sleep dropped because bedtime varied by 2 hours").
5. Test the scoring against sample datasets and expert review.
6. **Output:** a deterministic, tested scoring engine. Keep this code non-LLM so numbers are always correct.

### Phase 4: Agent Core (Weeks 10 to 15)

1. Define tools as functions: get\_metrics, get\_score, get\_trends, log\_meal, create\_reminder, search\_guidelines.
2. Build the Orchestrator and the Analysis and Coach agents in LangGraph using free LLM providers (Gemini Flash free tier / Ollama).
3. Build the RAG knowledge base using local open-source embeddings (sentence-transformers `all-MiniLM-L6-v2`) and pgvector; write retrieval tests.
4. Add long-term memory (preferences, past advice, outcomes).
5. Build the Safety Guardian: red-flag rules, scope limits, disclaimers, escalation messages.
6. Build the chat interface with streaming responses.
7. **Output:** an agent that answers questions and gives recommendations grounded in user data.

### Phase 5: Proactive Behaviour (Weeks 14 to 17)

1. Build the scheduler for morning briefs, evening check-ins and weekly reviews.
2. Build the Reminder/Action agent and free notification channels (Telegram Bot API for daily check-ins/nudges, FCM for mobile push, Resend free tier for emails).
3. Build the Report agent with open-source charts (Plotly / ReportLab / WeasyPrint) and PDF export.
4. Add goal adaptation (agent proposes a new target when the old one is too easy or too hard).
5. **Output:** the product acts without being asked.

### Phase 6: Evaluation, Safety and Security (Weeks 16 to 20)

1. Create an evaluation set of 200 or more test conversations and scenarios.
2. Measure factual accuracy, groundedness, safety (red-flag recall), tone and latency.
3. Red-team: prompt injection, medical misuse, self-harm, eating-disorder scenarios.
4. Penetration test and privacy review; encrypt sensitive fields; test data export and deletion.
5. Clinical or expert review of recommendations.
6. **Output:** an evaluation report with pass thresholds met.

### Phase 7: Closed Beta (Weeks 20 to 22)

1. Release to 50 to 100 users.
2. Track engagement, retention, score accuracy feedback and recommendation usefulness.
3. Fix the top 10 issues, tune prompts and nudge timing.
4. **Output:** go or no-go decision.

### Phase 8: Public Launch and Iteration (Weeks 23 to 24 and onward)

1. Launch on Play Store and App Store, plus the website.
2. Set up monitoring, support, incident response and cost dashboards.
3. Start the Phase 2 backlog: food photos, lab reports, voice, languages.
4. Run a monthly model, prompt and guideline review.

## 15. Suggested Team

- 1 Product manager
- 1 or 2 Backend/AI engineers
- 1 Mobile engineer
- 1 Data/ML engineer
- 1 UX designer (part time)
- 1 Medical advisor (consultant)
- 1 Legal/compliance advisor (consultant)

## 16. Success Metrics

| Area | Metric | Target (3 months after beta) |
| --- | --- | --- |
| Adoption | Onboarding completion | 70% or higher |
| Engagement | Weekly active users / total users | 40% or higher |
| Retention | Day-30 retention | 30% or higher |
| Outcome | Users improving their score by 10 points in 8 weeks | 35% or higher |
| Trust | Recommendation helpfulness rating | 4.0 / 5 or higher |
| Safety | Red-flag detection recall | 98% or higher |
| Quality | Answers grounded in user data | 95% or higher |
| Performance | p95 chat latency | Under 6 seconds |

## 17. Risks and Mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| LLM gives unsafe or wrong medical advice | High | Safety Guardian, RAG on trusted sources only, no diagnosis, expert review, strict evals |
| Data breach | High | Encryption, least privilege, audits, regional hosting, minimal data retention |
| Wearable data is noisy or missing | Medium | Validation, confidence levels in the score, ask the user to confirm |
| Users stop engaging | High | Small daily nudges, streaks, weekly wins, tune timing from data |
| Regulatory classification as a medical device | High | Keep to wellness claims, legal review, clear disclaimers |
| High LLM / API cost | Low (Eliminated) | Use 100% free-tier APIs (Google Gemini 2.0 Flash at 1,500 RPD free) or self-hosted Ollama (Llama 3.1 / Qwen 2.5) on local hardware/Oracle Free Tier; compute all health scores and analytics deterministically in Python/SQL without LLM calls. |
| Eating-disorder or mental-health sensitivity | High | Avoid extreme targets, safety rules for low-calorie goals, escalate to professional support |

## 18. Cost Notes: The 100% Free / Zero-Cost Architecture ($0 / Month)

VitalAgent can be developed, tested, and run in production for early users with **zero recurring software costs ($0.00 / month)** by utilizing open-source software, direct native device SDKs, and generous perpetual free tiers.

### 18.1 Paid vs. 100% Free Alternative Breakdown

| Component | Paid Tool in Original Plan | 100% Free Alternative | Monthly Savings / Why it Works |
| --- | --- | --- | --- |
| **Reasoning LLM** | Claude 3.5 Sonnet / Anthropic API ($3 - $15 / 1M tokens) | **Google Gemini 2.0 Flash (Free Tier via Google AI Studio)** or **Local Ollama (Llama 3.1 8B / Qwen 2.5)** | **Saved: $50–$300/mo.** Gemini free tier gives 15 RPM and 1,500 requests/day ($0). Ollama runs on any laptop/PC completely offline for $0 with 100% health privacy. |
| **Wearable Aggregator** | Terra API / Vital ($0.50–$1.50 per active user/mo) | **Direct Google Health Connect SDK & Apple HealthKit SDK** + Direct File Import (CSV/JSON/ZIP) | **Saved: $50–$500/mo.** Native OS health frameworks are completely free to integrate. No middleman aggregator needed. |
| **RAG Embeddings** | OpenAI `text-embedding-3-small` (Paid per token) | **Hugging Face `sentence-transformers` (`all-MiniLM-L6-v2`)** | **Saved: $10–$30/mo.** Runs locally in Python on CPU for $0; fast, accurate, zero latency/network dependency. |
| **Vector Database** | Pinecone / Qdrant Cloud ($70+/mo after free tier) | **`pgvector` inside PostgreSQL** (Self-hosted or Supabase Free Tier) | **Saved: $70/mo.** Embeddings live inside your existing relational DB for free. |
| **Food & Nutrition API** | Nutritionix / Edamam ($50–$300/mo) | **Open Food Facts API + USDA FoodData Central API** | **Saved: $50–$300/mo.** 100% free, community & government open food databases with millions of items and barcode lookup. |
| **Document/Lab OCR** | AWS Textract / Google Cloud Vision ($1.50 per 1k pages) | **Tesseract OCR / PyMuPDF + Gemini 2.0 Flash Vision (Free Tier)** | **Saved: $20–$50/mo.** Free open-source OCR + Gemini Flash handles images and multi-page lab PDFs natively for free. |
| **Messaging & Nudges** | WhatsApp Business API (per conversation fee: ₹0.40–₹0.80 per msg) | **Telegram Bot API + Firebase Cloud Messaging (FCM)** | **Saved: $30–$100/mo.** Telegram provides full interactive bot chat, rich buttons, and instant nudges for 100% free with no template approvals. FCM gives unlimited free mobile push. |
| **Authentication** | Auth0 ($35+/mo after 7.5k MAU) | **Supabase Auth or FastAPI native JWT + OAuth2** | **Saved: $35+/mo.** Supabase Auth supports 50,000 MAUs for free including Google and Apple login. |
| **Email Service** | AWS SES / SendGrid (Paid / card required) | **Resend (3,000 emails/mo free) or Brevo (300 emails/day free)** | **Saved: $15/mo.** Generous forever-free tiers for transactional emails. |
| **Observability** | LangSmith (Paid after credits) / Datadog | **Langfuse (Open-source self-hosted via Docker or free cloud tier)** | **Saved: $40+/mo.** Traces multi-agent runs, latency, and token metrics for $0. |
| **Cloud Hosting** | AWS / GCP (EC2, RDS, NAT Gateway: $60–$150/mo) | **Local Docker Compose ($0) OR Oracle Cloud Always Free Tier (4 OCPUs, 24GB RAM) + Vercel ($0) + Supabase ($0)** | **Saved: $60–$150/mo.** Entire production stack runs within permanent free tiers. |
| **Total Monthly Cost** | **Estimated $300 – $1,500+ / month** | **$0.00 / month (100% Free)** | **100% Free & Open-Source** |

### 18.2 Zero-Cost Operational Strategy

1. **Deterministic Analytics over LLM Calls:** Calculate all Health Scores, sub-scores, anomalies, and sleep/activity trends using Python (`pandas`, `numpy`, `scipy`). Never waste LLM tokens on pure math.
2. **Hybrid LLM Inference:**
   - Use Google AI Studio Gemini 2.0 Flash (Free Tier) for cloud-based multi-agent routing and coach reasoning (1,500 requests/day is more than enough for MVP testing).
   - Use Groq Cloud Free Tier for sub-second agent routing with open models like Llama 3.3 70B.
   - For users wanting maximum privacy, offer a 100% local Ollama backend (Llama 3.1 8B or Qwen 2.5) where health data never leaves the user's host machine.
3. **Zero Aggregator Tax:** Build direct native wrappers for Android Health Connect and iOS HealthKit. Users connect directly on-device without any recurring per-user SaaS tax.

## 19. Open Questions

1. Which regions and languages first?
2. Which wearables are the priority?
3. Will the product be free, subscription based, or B2B (corporates, clinics, gyms)?
4. Will lab reports be in the MVP or Phase 2?
5. Who is the medical advisor who signs off the scoring and safety rules?

## 20. Recommended Immediate Next Steps

1. Confirm the target user and the first 3 data sources.
2. Build a thin prototype in about 2 weeks: a FastAPI backend, a PostgreSQL/pgvector database (via Docker or Supabase Free Tier), CSV/Health Connect import, a deterministic Python health score, and a 100% free LLM-powered chat (Google Gemini 2.0 Flash free tier or Ollama with Llama 3.1/Qwen 2.5) with 3 tools (get\_metrics, get\_score, search\_guidelines) and local sentence-transformers embeddings.
3. Test it with 5 real people and use what you learn to finalise the MVP scope.
