"""
Base agent interface for the Mental Health Support Assistant.

All specialized agents inherit from this base class, ensuring
consistent behavior and interface across the agent pipeline.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import logging

from src.core.groq_client import GroqClient
from src.utils.helpers import extract_json_from_response

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    Abstract base class for all agents in the pipeline.
    
    Provides common functionality for:
    - LLM interaction via GROQ client
    - Response parsing and validation
    - Error handling and fallbacks
    """
    
    def __init__(self, groq_client: GroqClient, model: Optional[str] = None):
        """
        Initialize the base agent.
        
        Args:
            groq_client: GROQ API client instance
            model: Optional model override
        """
        self.groq_client = groq_client
        self.model = model
        self.name = self.__class__.__name__
        logger.info(f"Initialized {self.name}")
    
    @property
    @abstractmethod
    def system_prompt(self) -> str:
        """Get the system prompt for this agent."""
        pass
    
    @abstractmethod
    def format_user_prompt(self, **kwargs) -> str:
        """Format the user prompt with provided context."""
        pass
    
    @abstractmethod
    def parse_response(self, response: str) -> Any:
        """Parse and validate the LLM response."""
        pass
    
    @abstractmethod
    def get_fallback_response(self) -> Any:
        """Get a safe fallback response if processing fails."""
        pass
    
    def process(self, **kwargs) -> Any:
        """
        Process input through the agent.
        
        This is the main entry point for agent execution.
        Handles the full flow from prompt formatting to response parsing.
        
        Args:
            **kwargs: Context and input data for the agent
            
        Returns:
            Parsed and validated response from the agent
        """
        try:
            user_prompt = self.format_user_prompt(**kwargs)
            
            logger.debug(f"{self.name} processing with prompt length: {len(user_prompt)}")
            
            response = self.groq_client.generate_with_system(
                system_prompt=self.system_prompt,
                user_prompt=user_prompt,
                model=self.model,
                temperature=0.7,
                max_tokens=1024
            )
            
            parsed = self.parse_response(response)
            logger.info(f"{self.name} completed successfully")
            
            return parsed
            
        except Exception as e:
            logger.error(f"{self.name} failed: {str(e)}")
            return self.get_fallback_response()
    
    def _extract_json(self, response: str) -> Optional[Dict[str, Any]]:
        """
        Helper method to extract JSON from LLM response.
        
        Args:
            response: Raw LLM response text
            
        Returns:
            Parsed JSON dictionary or None
        """
        return extract_json_from_response(response)
