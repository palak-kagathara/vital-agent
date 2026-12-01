import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "VitalAgent - Agentic Health Assistant"
    VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"
    
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DEFAULT_DB: str = os.path.join(os.path.dirname(BASE_DIR), "vitalagent.db").replace("\\", "/")
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{DEFAULT_DB}")
    
    # 100% Free LLM Providers
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    DEFAULT_LLM_PROVIDER: str = os.getenv(
        "DEFAULT_LLM_PROVIDER",
        "groq" if os.getenv("GROQ_API_KEY") else ("gemini" if os.getenv("GEMINI_API_KEY") else "offline_engine")
    )
    
    # CORS
    CORS_ORIGINS: list[str] = ["*"]
    
    # Safety Disclaimer
    MEDICAL_DISCLAIMER: str = (
        "VitalAgent is a wellness and lifestyle intelligence assistant. "
        "It does not provide medical diagnosis, treatment plans, or prescriptions. "
        "Always consult a qualified healthcare professional for medical concerns."
    )

    class Config:
        env_file = ".env"
        extra = "allow"

settings = Settings()
