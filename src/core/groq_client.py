"""
GROQ API client wrapper with retry logic and error handling.

This module provides a unified interface for interacting with the GROQ API,
abstracting away the complexities of API calls and providing consistent
error handling across the application.
"""

import logging
from typing import Optional, Dict, Any, List

from groq import Groq
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from config.settings import get_settings

logger = logging.getLogger(__name__)


class GroqClient:
    """
    Wrapper for GROQ API interactions.
    
    Provides a simplified interface for making LLM calls with built-in
    retry logic and error handling. Supports multiple model tiers for
    different use cases.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the GROQ client.
        
        Args:
            api_key: Optional API key override. If not provided,
                     uses the key from settings.
        """
        self.settings = get_settings()
        self.api_key = api_key or self.settings.groq_api_key
        
        if not self.api_key:
            raise ValueError(
                "GROQ API key not provided. Set GROQ_API_KEY environment variable "
                "or pass api_key to GroqClient."
            )
        
        self.client = Groq(api_key=self.api_key)
        logger.info("GROQ client initialized successfully")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type(Exception),
        reraise=True
    )
    def generate(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
        response_format: Optional[Dict[str, str]] = None
    ) -> str:
        """
        Generate a completion from the GROQ API.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model to use. Defaults to primary_model from settings
            temperature: Sampling temperature (0.0-2.0)
            max_tokens: Maximum tokens in response
            response_format: Optional response format specification
            
        Returns:
            Generated text response
            
        Raises:
            Exception: If API call fails after retries
        """
        model = model or self.settings.primary_model
        
        try:
            kwargs = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            
            if response_format:
                kwargs["response_format"] = response_format
            
            response = self.client.chat.completions.create(**kwargs)
            
            result = response.choices[0].message.content
            logger.debug(f"Generated response from {model}: {result[:100]}...")
            
            return result
            
        except Exception as e:
            logger.error(f"GROQ API error with model {model}: {str(e)}")
            raise
    
    def generate_with_system(
        self,
        system_prompt: str,
        user_prompt: str,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1024
    ) -> str:
        """
        Generate a completion with system and user prompts.
        
        Convenience method for the common pattern of system + user messages.
        
        Args:
            system_prompt: System message setting the context
            user_prompt: User message with the actual request
            model: Model to use
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response
            
        Returns:
            Generated text response
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        return self.generate(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens
        )
    
    def get_model_for_task(self, task: str) -> str:
        """
        Get the appropriate model for a given task.
        
        Model selection strategy:
        - orchestrator: For high-level coordination
        - primary: For critical tasks (safety, input understanding)
        - reasoning: For strategy and emotional analysis
        - fast: For translation and response generation
        
        Args:
            task: Task identifier
            
        Returns:
            Model name to use
        """
        task_model_map = {
            "orchestration": self.settings.orchestrator_model,
            "input_understanding": self.settings.primary_model,
            "safety": self.settings.primary_model,
            "strategy": self.settings.reasoning_model,
            "response": self.settings.fast_model,
            "translation": self.settings.fast_model
        }
        return task_model_map.get(task, self.settings.primary_model)
