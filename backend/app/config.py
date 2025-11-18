"""
Configuration management for BHA Policy Monitoring Backend
Loads environment variables and provides centralized config access
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Supabase
    supabase_url: str
    supabase_key: str

    # Groq LLM
    groq_api_key: str

    # Scraper settings
    scrape_interval_hours: int = 24

    # App settings
    log_level: str = "INFO"
    app_name: str = "BHA Policy Monitoring"

    class Config:
        env_file = "../.env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra env vars like REACT_APP_*


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
