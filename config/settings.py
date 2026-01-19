"""
Application settings and configuration management.

This module centralizes all configuration for the Mental Health Support Assistant,
including model selection, API settings, and application parameters.
"""

import os
from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings with environment variable support.
    
    Model Selection Strategy:
    - ORCHESTRATOR_MODEL: llama-3.3-70b-versatile for high-level coordination
    - PRIMARY_MODEL: llama-3.3-70b-versatile for critical tasks (safety, input understanding)
    - REASONING_MODEL: qwen/qwen3-32b for strategy reasoning and emotional analysis
    - FAST_MODEL: meta-llama/llama-guard-4-12b for translation and response generation
    """
    
    # API Configuration
    groq_api_key: str = Field(default="", env="GROQ_API_KEY")
    
    # Model Configuration
    orchestrator_model: str = "llama-3.3-70b-versatile"
    primary_model: str = "llama-3.3-70b-versatile"
    reasoning_model: str = "qwen/qwen3-32b"
    fast_model: str = "llama-3.1-8b-instant"
    
    # Application Settings
    debug: bool = Field(default=False, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # Conversation Settings
    max_history_turns: int = 10
    max_emotional_trajectory: int = 5
    
    # Supported Languages
    supported_languages: list = ["en", "hi", "te", "bn"]
    language_names: dict = {
        "en": "English",
        "hi": "Hindi",
        "te": "Telugu",
        "bn": "Bengali"
    }
    
    # Safety Thresholds
    crisis_confidence_threshold: float = 0.7
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    
    Returns:
        Settings: Application settings singleton
    """
    return Settings()
