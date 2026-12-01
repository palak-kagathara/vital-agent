@echo off
TITLE VitalAgent - Health & Nutrition Assistant
color 0B

echo =====================================================================
echo                VitalAgent: Health Intelligence Portal
echo         Clinical RAG Grounding - Deterministic 6-Pillar Math
echo =====================================================================
echo.

cd /d "%~dp0"

echo [1/3] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.10+ from https://python.org and try again.
    pause
    exit /b 1
)

echo [2/3] Checking and verifying dependencies...
python -c "import fastapi, uvicorn, sklearn, sqlalchemy" >nul 2>&1
if %errorlevel% neq 0 (
    echo Dependencies not found. Installing requirements...
    pip install -r requirements.txt
)

echo [3/3] Starting VitalAgent Server...
echo.
echo Application will be available at: http://localhost:8000
echo Opening browser in 3 seconds...
echo (Press CTRL+C anytime in this window to stop the server)
echo.

start "" http://localhost:8000

python backend\run_server.py

pause
