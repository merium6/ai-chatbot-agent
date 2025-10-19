"""
Configuration management for the RAG AI Agent
Handles environment variables and settings
"""

from pydantic import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # OpenAI Configuration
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
    required_vars = [
        settings.openai_api_key,
        settings.pinecone_api_key,
        settings.pinecone_environment,
        settings.redis_url
    ]
    return all(var for var in required_vars)
