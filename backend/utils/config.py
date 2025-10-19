"""
Configuration management for the RAG AI Agent
Handles environment variables and settings
"""

from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # AI Provider Configuration
    groq_api_key: str = ""
    openai_api_key: str = ""
    
    # Pinecone Configuration
    pinecone_api_key: str = ""
    pinecone_environment: str = ""
    pinecone_index_name: str = "rag-ai-agent"
    
    # Redis Configuration
    redis_url: str = ""
    
    # Application Configuration
    debug: bool = False
    max_tokens: int = 1000
    temperature: float = 0.7
    ai_provider: str = "groq"  # "groq" or "openai"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# Global settings instance
_settings: Optional[Settings] = None

def get_settings() -> Settings:
    """Get application settings (singleton pattern)"""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings

def validate_settings() -> bool:
    """Validate that all required settings are present"""
    settings = get_settings()
    
    # Check AI provider configuration
    if settings.ai_provider == "groq":
        ai_key_valid = bool(settings.groq_api_key)
    else:
        ai_key_valid = bool(settings.openai_api_key)
    
    # For now, we'll make Redis optional since we can use in-memory storage
    redis_valid = True  # bool(settings.redis_url)
    
    return ai_key_valid and redis_valid
