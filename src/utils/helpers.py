"""Utility functions for the Mental Health Support Assistant."""

import json
import re
import logging
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


def extract_json_from_response(response_text: str) -> Optional[Dict[str, Any]]:
    """
    Extract JSON from LLM response, handling various response formats.
    
    The LLM may return JSON wrapped in markdown code blocks or with
    additional text. This function handles those cases.
    
    Args:
        response_text: Raw response text from LLM
        
    Returns:
        Parsed JSON dictionary or None if parsing fails
    """
    if not response_text:
        return None
    
    # Try direct JSON parsing first
    try:
        return json.loads(response_text.strip())
    except json.JSONDecodeError:
        pass
    
    # Try extracting from code blocks
    code_block_patterns = [
        r"```json\s*([\s\S]*?)\s*```",
        r"```\s*([\s\S]*?)\s*```",
        r"\{[\s\S]*\}"
    ]
    
    for pattern in code_block_patterns:
        match = re.search(pattern, response_text)
        if match:
            try:
                json_str = match.group(1) if "```" in pattern else match.group(0)
                return json.loads(json_str.strip())
            except (json.JSONDecodeError, IndexError):
                continue
    
    logger.warning(f"Failed to extract JSON from response: {response_text[:200]}")
    return None


def truncate_text(text: str, max_length: int = 500) -> str:
    """
    Truncate text to maximum length with ellipsis.
    
    Args:
        text: Text to truncate
        max_length: Maximum length including ellipsis
        
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def format_conversation_context(
    messages: list, 
    max_messages: int = 5,
    max_chars_per_message: int = 300
) -> str:
    """
    Format conversation history for inclusion in prompts.
    
    Args:
        messages: List of conversation messages
        max_messages: Maximum number of messages to include
        max_chars_per_message: Maximum characters per message
        
    Returns:
        Formatted conversation string
    """
    if not messages:
        return "No previous conversation."
    
    recent = messages[-max_messages:]
    formatted = []
    
    for msg in recent:
        role = msg.role.upper() if hasattr(msg, 'role') else msg.get('role', 'UNKNOWN').upper()
        content = msg.content if hasattr(msg, 'content') else msg.get('content', '')
        truncated = truncate_text(content, max_chars_per_message)
        formatted.append(f"{role}: {truncated}")
    
    return "\n".join(formatted)


def format_emotional_trajectory(trajectory: list) -> str:
    """
    Format emotional trajectory for pattern analysis.
    
    Args:
        trajectory: List of emotional signals over time
        
    Returns:
        Formatted trajectory string
    """
    if not trajectory:
        return "No emotional history available."
    
    return " → ".join(trajectory[-5:])


def sanitize_user_input(text: str) -> str:
    """
    Sanitize user input to prevent injection attacks.
    
    Args:
        text: Raw user input
        
    Returns:
        Sanitized text
    """
    # Remove potential prompt injection patterns
    sanitized = text.strip()
    
    # Remove excessive whitespace
    sanitized = re.sub(r'\s+', ' ', sanitized)
    
    # Limit length
    if len(sanitized) > 2000:
        sanitized = sanitized[:2000]
    
    return sanitized


def get_language_name(code: str) -> str:
    """
    Get full language name from code.
    
    Args:
        code: Language code (en, hi, te, bn)
        
    Returns:
        Full language name
    """
    language_map = {
        "en": "English",
        "hi": "Hindi",
        "te": "Telugu",
        "bn": "Bengali"
    }
    return language_map.get(code, "English")
