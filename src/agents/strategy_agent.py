"""
Support Strategy Agent for the Mental Health Support Assistant.

This agent is responsible for:
1. Analyzing the emotional state and needs of the user
2. Selecting appropriate therapeutic support strategies
3. Determining the optimal tone and response elements
4. Adapting strategy based on conversation context

Model: Uses qwen/qwen3-32b for its strong reasoning capabilities.
Strategy selection requires nuanced understanding of emotional states
and thoughtful selection of therapeutic approaches.
"""

from typing import Optional, List
import logging

from src.agents.base_agent import BaseAgent
from src.core.groq_client import GroqClient
from src.utils.schemas import SupportStrategyOutput, ConversationMessage
from src.utils.helpers import format_conversation_context, format_emotional_trajectory
from config.prompts import PromptTemplates

logger = logging.getLogger(__name__)


class SupportStrategyAgent(BaseAgent):
    """
    Agent for determining support strategy and response approach.
    
    Analyzes the user's emotional state, intent, and context to
    select the most appropriate therapeutic strategy and tone.
    """
    
    def __init__(self, groq_client: GroqClient):
        """
        Initialize the Support Strategy Agent.
        
        Args:
            groq_client: GROQ API client instance
        """
        model = groq_client.get_model_for_task("strategy")
        super().__init__(groq_client, model)
    
    @property
    def system_prompt(self) -> str:
        """Get the system prompt for strategy selection."""
        return PromptTemplates.STRATEGY_SYSTEM
    
    def format_user_prompt(
        self,
        normalized_english: str,
        emotional_signals: List[str],
        intent: str,
        risk_level: str,
        safe_mode_required: bool,
        emotional_trajectory: Optional[List[str]] = None,
        conversation_history: Optional[List[ConversationMessage]] = None,
        **kwargs
    ) -> str:
        """
        Format the user prompt for strategy determination.
        
        Args:
            normalized_english: Message normalized to English
            emotional_signals: Detected emotional signals
            intent: Detected user intent
            risk_level: Assessed risk level
            safe_mode_required: Whether safe mode is active
            emotional_trajectory: Recent emotional states
            conversation_history: Previous messages
            
        Returns:
            Formatted prompt string
        """
        trajectory_str = format_emotional_trajectory(emotional_trajectory or [])
        context = format_conversation_context(conversation_history or [], max_messages=5)
        
        return PromptTemplates.STRATEGY_USER.format(
            normalized_english=normalized_english,
            emotional_signals=", ".join(emotional_signals) if emotional_signals else "None detected",
            intent=intent,
            risk_level=risk_level,
            safe_mode_required=safe_mode_required,
            emotional_trajectory=trajectory_str,
            conversation_context=context
        )
    
    def parse_response(self, response: str) -> SupportStrategyOutput:
        """
        Parse and validate the LLM response.
        
        Args:
            response: Raw LLM response text
            
        Returns:
            Validated SupportStrategyOutput
        """
        json_data = self._extract_json(response)
        
        if json_data:
            try:
                return SupportStrategyOutput(**json_data)
            except Exception as e:
                logger.warning(f"Failed to parse strategy response: {e}")
        
        return self.get_fallback_response()
    
    def get_fallback_response(self) -> SupportStrategyOutput:
        """
        Get a safe fallback response if processing fails.
        
        Defaults to active listening as the safest approach.
        
        Returns:
            Default SupportStrategyOutput
        """
        return SupportStrategyOutput(
            strategy="active_listening",
            emotional_acknowledgment="I hear you and I'm here to listen.",
            suggested_response_elements=["validate_feelings", "express_care"],
            tone="warm",
            reasoning="Fallback to active listening strategy."
        )
    
    def process(
        self,
        normalized_english: str,
        emotional_signals: List[str],
        intent: str,
        risk_level: str,
        safe_mode_required: bool,
        emotional_trajectory: Optional[List[str]] = None,
        conversation_history: Optional[List[ConversationMessage]] = None,
        **kwargs
    ) -> SupportStrategyOutput:
        """
        Determine the support strategy for the current context.
        
        For crisis situations, automatically switches to crisis_support strategy.
        
        Args:
            normalized_english: Message normalized to English
            emotional_signals: Detected emotional signals
            intent: Detected user intent
            risk_level: Assessed risk level
            safe_mode_required: Whether safe mode is active
            emotional_trajectory: Recent emotional states
            conversation_history: Previous messages
            
        Returns:
            SupportStrategyOutput with strategy recommendation
        """
        # For crisis situations, use crisis support strategy
        if risk_level in ["high", "critical"] or safe_mode_required:
            if risk_level == "critical":
                return SupportStrategyOutput(
                    strategy="crisis_support",
                    emotional_acknowledgment="I hear you, and what you're feeling matters.",
                    suggested_response_elements=[
                        "validate_feelings",
                        "express_care",
                        "provide_hope"
                    ],
                    tone="compassionate",
                    reasoning="Critical risk level requires crisis support response."
                )
        
        # Normal processing for non-crisis situations
        result = super().process(
            normalized_english=normalized_english,
            emotional_signals=emotional_signals,
            intent=intent,
            risk_level=risk_level,
            safe_mode_required=safe_mode_required,
            emotional_trajectory=emotional_trajectory,
            conversation_history=conversation_history,
            **kwargs
        )
        
        # Override strategy for high risk even if LLM suggests otherwise
        if risk_level == "high" and result.strategy != "crisis_support":
            result.strategy = "crisis_support"
            logger.info("Overriding strategy to crisis_support for high risk")
        
        return result
