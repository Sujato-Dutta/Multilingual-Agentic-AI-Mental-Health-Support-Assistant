"""
Input Understanding Agent for the Mental Health Support Assistant.

This agent is responsible for:
1. Detecting the language of user input
2. Normalizing input to canonical English
3. Extracting emotional signals and intent
4. Handling code-switching (mixed language)

Model: Uses the primary model (llama-3.3-70b-versatile) for highest accuracy
in language understanding across supported languages.
"""

from typing import Optional, List
import logging

from src.agents.base_agent import BaseAgent
from src.core.groq_client import GroqClient
from src.utils.schemas import InputUnderstandingOutput, ConversationMessage
from src.utils.helpers import format_conversation_context
from config.prompts import PromptTemplates

logger = logging.getLogger(__name__)


class InputUnderstandingAgent(BaseAgent):
    """
    Agent for processing and understanding user input.
    
    Performs language detection, normalization to English, and
    extraction of emotional signals and intent from user messages.
    """
    
    def __init__(self, groq_client: GroqClient):
        """
        Initialize the Input Understanding Agent.
        
        Args:
            groq_client: GROQ API client instance
        """
        model = groq_client.get_model_for_task("input_understanding")
        super().__init__(groq_client, model)
    
    @property
    def system_prompt(self) -> str:
        """Get the system prompt for input understanding."""
        return PromptTemplates.INPUT_UNDERSTANDING_SYSTEM
    
    def format_user_prompt(
        self,
        user_message: str,
        conversation_history: Optional[List[ConversationMessage]] = None,
        **kwargs
    ) -> str:
        """
        Format the user prompt with message and context.
        
        Args:
            user_message: The user's input message
            conversation_history: Previous conversation messages
            
        Returns:
            Formatted prompt string
        """
        context = format_conversation_context(conversation_history or [])
        
        return PromptTemplates.INPUT_UNDERSTANDING_USER.format(
            user_message=user_message,
            conversation_context=context
        )
    
    def parse_response(self, response: str) -> InputUnderstandingOutput:
        """
        Parse and validate the LLM response.
        
        Args:
            response: Raw LLM response text
            
        Returns:
            Validated InputUnderstandingOutput
        """
        json_data = self._extract_json(response)
        
        if json_data:
            try:
                return InputUnderstandingOutput(**json_data)
            except Exception as e:
                logger.warning(f"Failed to parse response into schema: {e}")
        
        return self.get_fallback_response()
    
    def get_fallback_response(self) -> InputUnderstandingOutput:
        """
        Get a safe fallback response if processing fails.
        
        Returns:
            Default InputUnderstandingOutput assuming English input
        """
        return InputUnderstandingOutput(
            detected_language="en",
            normalized_english="",
            emotional_signals=[],
            intent="unclear",
            code_switching_detected=False,
            confidence=0.5
        )
    
    def process(
        self,
        user_message: str,
        conversation_history: Optional[List[ConversationMessage]] = None,
        **kwargs
    ) -> InputUnderstandingOutput:
        """
        Process user input to extract understanding.
        
        Args:
            user_message: The user's input message
            conversation_history: Previous conversation messages
            
        Returns:
            InputUnderstandingOutput with analysis results
        """
        result = super().process(
            user_message=user_message,
            conversation_history=conversation_history,
            **kwargs
        )
        
        # Ensure normalized_english is populated
        if isinstance(result, InputUnderstandingOutput) and not result.normalized_english:
            result.normalized_english = user_message
        
        return result
