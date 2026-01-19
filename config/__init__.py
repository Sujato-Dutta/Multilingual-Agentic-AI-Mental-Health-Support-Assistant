"""Configuration module for the Mental Health Support Assistant."""

from .settings import Settings, get_settings
from .prompts import PromptTemplates

__all__ = ["Settings", "get_settings", "PromptTemplates"]
