import os
import mimetypes

# Fix Windows registry MIME type mapping (Windows often sets .js to text/plain, breaking ES modules)
mimetypes.init()
mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("image/svg+xml", ".svg")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.config import settings
from app.database import engine, Base
from app.routes import health, metrics, nutrition, chat, reports, privacy
from app.seed_data import seed_database

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI App
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Agentic Health Assistant with deterministic multi-pillar scoring, LangGraph multi-agent orchestration, and Safety Guardian clinical guardrails."
)

# Enable CORS for local web development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers under /api/v1
app.include_router(health.router, prefix=settings.API_V1_PREFIX)
app.include_router(metrics.router, prefix=settings.API_V1_PREFIX)
app.include_router(nutrition.router, prefix=settings.API_V1_PREFIX)
app.include_router(chat.router, prefix=settings.API_V1_PREFIX)
app.include_router(reports.router, prefix=settings.API_V1_PREFIX)
app.include_router(privacy.router, prefix=settings.API_V1_PREFIX)

@app.on_event("startup")
def on_startup():
    # Auto-seed initial baseline if empty
    seed_database()

@app.get("/api/status")
def api_status():
    return {
        "app": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "healthy",
        "documentation": "/docs",
        "zero_cost_stack": {
            "llm": "Google Gemini 2.0 Flash (Free Tier) / Groq / Local Ollama / Deterministic Clinical Coach",
            "database": "SQLite (Local $0) or PostgreSQL / pgvector ($0 Supabase Tier)",
            "embeddings": "Hugging Face / TF-IDF Vector Store (100% Free CPU inference)",
            "food_data": "Open Food Facts & ICMR-NIN public datasets ($0)"
        }
    }

# Mount static frontend build if it exists
dist_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../frontend/dist"))
if os.path.exists(dist_path):
    app.mount("/", StaticFiles(directory=dist_path, html=True), name="frontend")
