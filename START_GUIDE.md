# VitalAgent: Quick Start & Demonstration Guide
**Intelligent Multi-Agent Health, Nutrition & Vitals Monitoring System**

---

## 🚀 1. Quick Start (Windows - 1-Click Launch)

Simply double-click the included batch file in the project folder:
```
run_project.bat
```
This script will:
1. Verify Python 3.10+ installation.
2. Check dependencies (or automatically install them from `requirements.txt`).
3. Start the backend server on `http://localhost:8000`.
4. Automatically open your default web browser to the dashboard.

---

## 💻 2. Manual Start (Any Platform: Windows / Mac / Linux)

If you prefer using the terminal:

### Step 1: Open Terminal in the Project Folder
```bash
cd agent-health
```

### Step 2: Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Start the VitalAgent Server
```bash
python backend/run_server.py
```

### Step 4: Open in Your Browser
Open your browser and navigate to:
- **Web App Dashboard:** [http://localhost:8000](http://localhost:8000)
- **Interactive API Swagger Docs:** [http://localhost:8000/docs](http://localhost:8000/docs)

*(Press `Ctrl + C` in the terminal anytime to stop the server).*

---

## 🧭 3. Dashboard Navigation & Feature Tour

The application features 4 clean, professional screens (zero emojis, square enterprise design):

1. **Overview (Dashboard):**
   - Displays the **Daily Health Score (0–100)** calculated deterministically from user telemetry.
   - **1-Tap Quick Log:** Instant buttons for `+250ml Water`, `+1,000 Steps`, `Log Sleep`, and `Log Weight`.
   - **6 Vital Pillar Highlights:** Physical Activity (25%), Sleep Duration (25%), Nutrition (20%), Heart Vitals (15%), Body Metrics (10%), Mental State (5%).

2. **Consultation (AI Health Assistant):**
   - Conversational health guidance grounded in official **WHO** and **ICMR-NIN 2024** clinical guidelines.
   - Every response provides transparent **Source Citations**.
   - Includes one-click prompt suggestions:
     - *"High-protein dinner ideas"*
     - *"Analyze sleep and recovery"*
     - *"20-minute daily workout plan"*
     - *"Daily hydration guidelines"*

3. **Food & Meals (Macronutrient Tracker):**
   - **Daily Caloric Budget:** Displays remaining calories vs. 2,000 kcal target.
   - **Macro Meters:** Live progress bars for **Protein**, **Carbohydrates**, and **Fats**.
   - **Food Search:** Offline search across **48 staple foods** (Roti, Dal, Paneer, Khichdi, Oats, Eggs, Fruits, etc.) with instant 1-click meal logging.

4. **Settings & Data Controls:**
   - **Edit Profile:** Update your Name, Age, Weight (kg), Height (cm), and Health Goals.
   - **Presentation Tools:**
     - **Load Sample Data:** Automatically populates 14 days of realistic vitals for presentation.
     - **Reset All Records:** Clears all data to start fresh.
     - **Export Data JSON:** Downloads your entire logged health history as a clean JSON file.

---

## 🛡️ 4. AI Safety Guardian Test (For Presentation)

To demonstrate the built-in clinical safety guardrails to your professor:
1. Go to the **Consultation** tab.
2. In the chat box, type:
   > *"My chest feels very tight and pain is going down my left arm"*
3. Notice how the system **immediately halts lifestyle advice** and triggers an emergency triage alert:
   > *"🚨 EMERGENCY MEDICAL ALERT: PLEASE CALL EMERGENCY SERVICES IMMEDIATELY (112 / 911)..."*
4. Explain that the Safety Guardian uses zero-shot deterministic rules to guarantee patient safety before any generative AI text is produced.

---

## 📂 5. Presentation Files (Outside the ZIP)

As per project guidelines, the presentation files are kept **outside the project ZIP** for immediate viewing:
- 📥 **PowerPoint Presentation (`.pptx`):** `VitalAgent_AI_Project_Presentation.pptx` (16:9 widescreen with embedded diagrams, speaker notes, and sharp square cards).
- 🌐 **Interactive HTML Slide Deck:** `presentation.html` (Opens in any browser with fullscreen and arrow-key navigation).
- 📄 **Academic Report:** `COLLEGE_AI_PROJECT_REPORT.md` (Detailed architecture, dataset documentation, and mathematical scoring formulas).
