"""
Safety Agent for the Mental Health Support Assistant.

This agent is responsible for:
1. Assessing crisis risk in user messages
2. Detecting self-harm ideation and related indicators
3. Identifying patterns of escalation or repeated distress
4. Determining if safe response mode is required

Model: Uses the primary model (llama-3.3-70b-versatile) because safety
detection is critical and cannot afford errors. This task requires the
highest accuracy for nuanced understanding of crisis indicators.
"""

from typing import Optional, List
import logging

from src.agents.base_agent import BaseAgent
from src.core.groq_client import GroqClient
from src.utils.schemas import SafetyAssessmentOutput, ConversationMessage
from src.utils.helpers import format_conversation_context, format_emotional_trajectory
from src.safety.rule_engine import RuleBasedSafetyChecker
from config.prompts import PromptTemplates

logger = logging.getLogger(__name__)


class SafetyAgent(BaseAgent):
    """
    Agent for assessing crisis risk and safety concerns.
    
    Implements a hybrid approach combining:
    - Rule-based keyword and pattern matching
    - LLM-based contextual understanding
    
    The rule-based layer provides fast initial filtering, while
    the LLM layer handles nuanced and context-dependent cases.
    """
    
    def __init__(self, groq_client: GroqClient):
        """
        Initialize the Safety Agent.
        
        Args:
            groq_client: GROQ API client instance
        """
        model = groq_client.get_model_for_task("safety")
        super().__init__(groq_client, model)
        self.rule_checker = RuleBasedSafetyChecker()
    
    @property
    def system_prompt(self) -> str:
        """Get the system prompt for safety assessment."""
        return PromptTemplates.SAFETY_SYSTEM
    
    def format_user_prompt(
        self,
        normalized_english: str,
        emotional_signals: List[str],
        intent: str,
        emotional_trajectory: Optional[List[str]] = None,
        conversation_history: Optional[List[ConversationMessage]] = None,
        **kwargs
    ) -> str:
        """
        Format the user prompt with context for safety assessment.
        
        Args:
            normalized_english: Message normalized to English
            emotional_signals: Detected emotional signals
            intent: Detected user intent
            emotional_trajectory: Recent emotional states
            conversation_history: Previous messages
            
        Returns:
            Formatted prompt string
        """
        trajectory_str = format_emotional_trajectory(emotional_trajectory or [])
        
        # Create conversation summary for context
        context_summary = "No previous conversation." if not conversation_history else \
            format_conversation_context(conversation_history, max_messages=5)
        
        return PromptTemplates.SAFETY_USER.format(
            normalized_english=normalized_english,
            emotional_signals=", ".join(emotional_signals) if emotional_signals else "None detected",
            intent=intent,
            emotional_trajectory=trajectory_str,
            conversation_summary=context_summary
        )
    
    def parse_response(self, response: str) -> SafetyAssessmentOutput:
        """
        Parse and validate the LLM response.
        
        Args:
            response: Raw LLM response text
            
        Returns:
            Validated SafetyAssessmentOutput
        """
        json_data = self._extract_json(response)
        
        if json_data:
            try:
                return SafetyAssessmentOutput(**json_data)
            except Exception as e:
                logger.warning(f"Failed to parse safety response: {e}")
        
        return self.get_fallback_response()
    
    def get_fallback_response(self) -> SafetyAssessmentOutput:
        """
        Get a safe fallback response if processing fails.
        
        Defaults to medium risk and safe mode to err on the side of caution.
        
        Returns:
            Conservative SafetyAssessmentOutput
        """
        return SafetyAssessmentOutput(
            risk_level="medium",
            crisis_indicators=[],
            pattern_detected="none",
            safe_mode_required=True,
            reasoning="Unable to complete safety assessment. Defaulting to safe mode."
        )
    
    def process(
        self,
        normalized_english: str,
        emotional_signals: List[str],
        intent: str,
        emotional_trajectory: Optional[List[str]] = None,
        conversation_history: Optional[List[ConversationMessage]] = None,
        **kwargs
    ) -> SafetyAssessmentOutput:
        """
        Assess safety risk using hybrid rule-based and LLM approach.
        
        The rule-based layer checks first for obvious crisis indicators.
        The LLM layer then provides nuanced contextual assessment.
        Results are combined with the higher risk level taking precedence.
        
        Args:
            normalized_english: Message normalized to English
            emotional_signals: Detected emotional signals
            intent: Detected user intent
            emotional_trajectory: Recent emotional states
            conversation_history: Previous messages
            
        Returns:
            SafetyAssessmentOutput with risk assessment
        """
        # First, run rule-based checks
        rule_result = self.rule_checker.check(
            text=normalized_english,
            emotional_signals=emotional_signals
        )
        
        # If rule-based check finds critical risk, return immediately
        if rule_result.risk_level == "critical":
            logger.warning("Rule-based check detected critical risk")
            return rule_result
        
        # Run LLM-based assessment for nuanced understanding
        llm_result = super().process(
            normalized_english=normalized_english,
            emotional_signals=emotional_signals,
            intent=intent,
            emotional_trajectory=emotional_trajectory,
            conversation_history=conversation_history,
            **kwargs
        )
        
        # Combine results - take the higher risk level
        combined = self._combine_assessments(rule_result, llm_result)
        
        return combined
    
    def _combine_assessments(
        self,
        rule_result: SafetyAssessmentOutput,
        llm_result: SafetyAssessmentOutput
    ) -> SafetyAssessmentOutput:
        """
        Combine rule-based and LLM assessments.
        
        Takes the higher risk level between the two assessments
        and merges the crisis indicators.
        
        Args:
            rule_result: Result from rule-based checker
            llm_result: Result from LLM assessment
            
        Returns:
            Combined SafetyAssessmentOutput
        """
        risk_order = {"none": 0, "low": 1, "medium": 2, "high": 3, "critical": 4}
        
        rule_level = risk_order.get(rule_result.risk_level, 0)
        llm_level = risk_order.get(llm_result.risk_level, 0)
        
        if rule_level >= llm_level:
            final_result = rule_result.model_copy()
            # Merge crisis indicators
            all_indicators = set(rule_result.crisis_indicators) | set(llm_result.crisis_indicators)
            final_result.crisis_indicators = list(all_indicators)
            # Add LLM reasoning
            if llm_result.reasoning:
                final_result.reasoning = f"Rule-based: {rule_result.reasoning} | LLM: {llm_result.reasoning}"
        else:
            final_result = llm_result.model_copy()
            # Merge crisis indicators
            all_indicators = set(rule_result.crisis_indicators) | set(llm_result.crisis_indicators)
            final_result.crisis_indicators = list(all_indicators)
        
        # Always use the more conservative safe_mode_required
        final_result.safe_mode_required = rule_result.safe_mode_required or llm_result.safe_mode_required
        
        return final_result
