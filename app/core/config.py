# app/core/config.py

class Settings:
    PROJECT_TITLE: str = "Automated Smart Resume Screener & Recruiter Engine"
    PROJECT_VERSION: str = "1.0.0"
    
    # We will use a lightweight local SQLite file database
    DATABASE_URL: str = "sqlite:///./smart_screener.db"
    
    # Global business logic: default matching threshold percentage
    DEFAULT_PASS_THRESHOLD: float = 60.0

settings = Settings()