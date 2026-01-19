"""
Response Generator Agent for the Mental Health Support Assistant.

This agent is responsible for:
1. Synthesizing supportive responses based on strategy
2. Translating responses to the user's language
3. Preserving emotional tone during translation
4. Including appropriate disclaimers when needed

Model: Uses meta-llama/llama-guard-4-12b for its safety-aware content
generation and efficient translation capabilities.
"""

from typing import Optional, List
import logging

from src.agents.base_agent import BaseAgent
from src.core.groq_client import GroqClient
from src.utils.schemas import ResponseGeneratorOutput, ConversationMessage
from src.utils.helpers import format_conversation_context, get_language_name
from config.prompts import PromptTemplates

logger = logging.getLogger(__name__)


class ResponseGeneratorAgent(BaseAgent):
    """
    Agent for generating and translating supportive responses.
    
    Creates empathetic, supportive responses based on the determined
    strategy and translates them to the user's language while
    preserving emotional warmth and tone.
    """
    
    def __init__(self, groq_client: GroqClient):
        """
        Initialize the Response Generator Agent.
        
        Args:
            groq_client: GROQ API client instance
        """
        model = groq_client.get_model_for_task("response")
        super().__init__(groq_client, model)
    
    @property
    def system_prompt(self) -> str:
        """Get the system prompt for response generation."""
        return PromptTemplates.RESPONSE_SYSTEM
    
    def format_user_prompt(
        self,
        strategy: str,
        emotional_acknowledgment: str,
        response_elements: List[str],
        tone: str,
        target_language: str,
        safe_mode_required: bool,
        risk_level: str,
        user_context: str,
        conversation_history: Optional[List[ConversationMessage]] = None,
        **kwargs
    ) -> str:
        """
        Format the user prompt for response generation.
        
        Args:
            strategy: Selected support strategy
            emotional_acknowledgment: Acknowledgment phrase
            response_elements: Elements to include
            tone: Response tone
            target_language: Language code for response
            safe_mode_required: Whether safe mode is active
            risk_level: Current risk level
            user_context: Original user message context
            conversation_history: Previous messages
            
        Returns:
            Formatted prompt string
        """
        context = format_conversation_context(conversation_history or [], max_messages=3)
        language_name = get_language_name(target_language)
        
        return PromptTemplates.RESPONSE_USER.format(
            strategy=strategy,
            emotional_acknowledgment=emotional_acknowledgment,
            response_elements=", ".join(response_elements),
            tone=tone,
            target_language=target_language,
            language_name=language_name,
            safe_mode_required=safe_mode_required,
            risk_level=risk_level,
            user_context=user_context[:500],  # Limit context length
            conversation_context=context
        )
    
    def parse_response(self, response: str) -> ResponseGeneratorOutput:
        """
        Parse and validate the LLM response.
        
        Args:
            response: Raw LLM response text
            
        Returns:
            Validated ResponseGeneratorOutput
        """
        json_data = self._extract_json(response)
        
        if json_data:
            try:
                return ResponseGeneratorOutput(**json_data)
            except Exception as e:
                logger.warning(f"Failed to parse response generation output: {e}")
        
        return self.get_fallback_response()
    
    def get_fallback_response(self) -> ResponseGeneratorOutput:
        """
        Get a safe fallback response if processing fails.
        
        Returns:
            Default supportive ResponseGeneratorOutput
        """
        fallback_text = (
            "I'm here to listen and support you. "
            "Thank you for sharing with me. "
            "Please feel free to continue when you're ready."
        )
        return ResponseGeneratorOutput(
            english_response=fallback_text,
            translated_response=fallback_text,
            emotional_tone_preserved=True,
            safety_disclaimer_included=False
        )
    
    def process(
        self,
        strategy: str,
        emotional_acknowledgment: str,
        response_elements: List[str],
        tone: str,
        target_language: str,
        safe_mode_required: bool,
        risk_level: str,
        user_context: str,
        conversation_history: Optional[List[ConversationMessage]] = None,
        **kwargs
    ) -> ResponseGeneratorOutput:
        """
        Generate a supportive response and translate if needed.
        
        For crisis situations, uses the crisis response template
        as a foundation for the response.
        
        Args:
            strategy: Selected support strategy
            emotional_acknowledgment: Acknowledgment phrase
            response_elements: Elements to include
            tone: Response tone
            target_language: Language code for response
            safe_mode_required: Whether safe mode is active
            risk_level: Current risk level
            user_context: Original user message context
            conversation_history: Previous messages
            
        Returns:
            ResponseGeneratorOutput with final response
        """
        result = super().process(
            strategy=strategy,
            emotional_acknowledgment=emotional_acknowledgment,
            response_elements=response_elements,
            tone=tone,
            target_language=target_language,
            safe_mode_required=safe_mode_required,
            risk_level=risk_level,
            user_context=user_context,
            conversation_history=conversation_history,
            **kwargs
        )
        
        # Ensure we have a translated response
        if isinstance(result, ResponseGeneratorOutput):
            if not result.translated_response:
                result.translated_response = result.english_response
            
            # For English, make sure they match
            if target_language == "en":
                result.translated_response = result.english_response
        
        return result
