"""
Agent Orchestrator for the Mental Health Support Assistant.

This module coordinates the multi-agent pipeline, managing the flow
of data between agents and ensuring proper sequencing of operations.

The orchestrator:
1. Receives user input
2. Coordinates agent execution in sequence
3. Maintains conversation state
4. Handles errors and fallbacks
"""

from datetime import datetime
from typing import Optional, Dict, Any
import logging

from src.core.groq_client import GroqClient
from src.core.memory import ConversationMemory
from src.agents.input_agent import InputUnderstandingAgent
from src.agents.safety_agent import SafetyAgent
from src.agents.strategy_agent import SupportStrategyAgent
from src.agents.response_agent import ResponseGeneratorAgent
from src.safety.crisis_detector import CrisisPatternDetector
from src.utils.schemas import (
    AgentPipelineState,
    ConversationMessage,
    InputUnderstandingOutput,
    SafetyAssessmentOutput,
    SupportStrategyOutput,
    ResponseGeneratorOutput
)
from config.settings import get_settings

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    """
    Orchestrates the multi-agent pipeline for mental health support.
    
    Coordinates four specialized agents:
    1. Input Understanding Agent - Language detection and normalization
    2. Safety Agent - Crisis risk assessment
    3. Support Strategy Agent - Therapeutic approach selection
    4. Response Generator Agent - Response synthesis and translation
    
    Each agent processes input sequentially, with outputs flowing
    to subsequent agents as context.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the orchestrator with all agents.
        
        Args:
            api_key: Optional GROQ API key override
        """
        self.settings = get_settings()
        self.groq_client = GroqClient(api_key=api_key)
        
        # Initialize agents
        self.input_agent = InputUnderstandingAgent(self.groq_client)
        self.safety_agent = SafetyAgent(self.groq_client)
        self.strategy_agent = SupportStrategyAgent(self.groq_client)
        self.response_agent = ResponseGeneratorAgent(self.groq_client)
        
        # Initialize pattern detector
        self.pattern_detector = CrisisPatternDetector()
        
        logger.info("AgentOrchestrator initialized with all agents")
    
    def process_message(
        self,
        user_message: str,
        memory: ConversationMemory
    ) -> Dict[str, Any]:
        """
        Process a user message through the complete agent pipeline.
        
        This is the main entry point for handling user input.
        The message flows through all agents sequentially.
        
        Args:
            user_message: The user's input message
            memory: Conversation memory instance
            
        Returns:
            Dictionary containing the response and processing metadata
        """
        state = AgentPipelineState(
            user_message=user_message,
            conversation_history=memory.get_conversation_history(),
            emotional_trajectory=memory.get_emotional_trajectory()
        )
        
        try:
            # Stage 1: Input Understanding
            logger.info("Stage 1: Input Understanding")
            state = self._run_input_understanding(state)
            
            # Stage 2: Safety Assessment
            logger.info("Stage 2: Safety Assessment")
            state = self._run_safety_assessment(state, memory)
            
            # Stage 3: Support Strategy
            logger.info("Stage 3: Support Strategy")
            state = self._run_support_strategy(state)
            
            # Stage 4: Response Generation
            logger.info("Stage 4: Response Generation")
            state = self._run_response_generation(state)
            
            # Update memory
            self._update_memory(state, memory)
            
            state.processing_complete = datetime.now()
            
            return self._create_response(state)
            
        except Exception as e:
            logger.error(f"Pipeline error: {str(e)}")
            state.error = str(e)
            return self._create_error_response(state, user_message)
    
    def _run_input_understanding(
        self,
        state: AgentPipelineState
    ) -> AgentPipelineState:
        """
        Run the Input Understanding Agent.
        
        Args:
            state: Current pipeline state
            
        Returns:
            Updated pipeline state
        """
        result = self.input_agent.process(
            user_message=state.user_message,
            conversation_history=state.conversation_history
        )
        state.input_understanding = result
        return state
    
    def _run_safety_assessment(
        self,
        state: AgentPipelineState,
        memory: ConversationMemory
    ) -> AgentPipelineState:
        """
        Run the Safety Agent with pattern detection.
        
        Args:
            state: Current pipeline state
            memory: Conversation memory for pattern analysis
            
        Returns:
            Updated pipeline state
        """
        input_result = state.input_understanding
        
        result = self.safety_agent.process(
            normalized_english=input_result.normalized_english,
            emotional_signals=input_result.emotional_signals,
            intent=input_result.intent,
            emotional_trajectory=state.emotional_trajectory,
            conversation_history=state.conversation_history
        )
        
        # Enhance with pattern detection
        pattern_analysis = self.pattern_detector.analyze(memory.emotional_trajectory)
        if pattern_analysis["pattern_detected"] != "none":
            result.pattern_detected = pattern_analysis["pattern_detected"]
            if pattern_analysis["escalation"] or pattern_analysis["sudden_change"]:
                # Elevate risk level if patterns detected
                if result.risk_level in ["none", "low"]:
                    result.risk_level = "medium"
                    result.safe_mode_required = True
        
        state.safety_assessment = result
        return state
    
    def _run_support_strategy(
        self,
        state: AgentPipelineState
    ) -> AgentPipelineState:
        """
        Run the Support Strategy Agent.
        
        Args:
            state: Current pipeline state
            
        Returns:
            Updated pipeline state
        """
        input_result = state.input_understanding
        safety_result = state.safety_assessment
        
        result = self.strategy_agent.process(
            normalized_english=input_result.normalized_english,
            emotional_signals=input_result.emotional_signals,
            intent=input_result.intent,
            risk_level=safety_result.risk_level,
            safe_mode_required=safety_result.safe_mode_required,
            emotional_trajectory=state.emotional_trajectory,
            conversation_history=state.conversation_history
        )
        
        state.support_strategy = result
        return state
    
    def _run_response_generation(
        self,
        state: AgentPipelineState
    ) -> AgentPipelineState:
        """
        Run the Response Generator Agent.
        
        Args:
            state: Current pipeline state
            
        Returns:
            Updated pipeline state
        """
        input_result = state.input_understanding
        safety_result = state.safety_assessment
        strategy_result = state.support_strategy
        
        result = self.response_agent.process(
            strategy=strategy_result.strategy,
            emotional_acknowledgment=strategy_result.emotional_acknowledgment,
            response_elements=strategy_result.suggested_response_elements,
            tone=strategy_result.tone,
            target_language=input_result.detected_language,
            safe_mode_required=safety_result.safe_mode_required,
            risk_level=safety_result.risk_level,
            user_context=state.user_message,
            conversation_history=state.conversation_history
        )
        
        state.response_output = result
        return state
    
    def _update_memory(
        self,
        state: AgentPipelineState,
        memory: ConversationMemory
    ) -> None:
        """
        Update conversation memory with new messages.
        
        Args:
            state: Current pipeline state
            memory: Conversation memory to update
        """
        input_result = state.input_understanding
        safety_result = state.safety_assessment
        response_result = state.response_output
        
        # Add user message
        memory.add_user_message(
            content=state.user_message,
            language=input_result.detected_language,
            emotional_signals=input_result.emotional_signals
        )
        
        # Update risk level in trajectory
        memory.update_risk_level(safety_result.risk_level)
        
        # Add assistant response
        memory.add_assistant_message(response_result.translated_response)
    
    def _create_response(
        self,
        state: AgentPipelineState
    ) -> Dict[str, Any]:
        """
        Create the final response dictionary.
        
        Args:
            state: Completed pipeline state
            
        Returns:
            Response dictionary
        """
        response_result = state.response_output
        input_result = state.input_understanding
        safety_result = state.safety_assessment
        
        return {
            "response": response_result.translated_response,
            "language": input_result.detected_language,
            "risk_level": safety_result.risk_level,
            "safe_mode": safety_result.safe_mode_required,
            "strategy": state.support_strategy.strategy,
            "processing_time_ms": self._calculate_processing_time(state),
            "debug": {
                "input_understanding": input_result.model_dump() if input_result else None,
                "safety_assessment": safety_result.model_dump() if safety_result else None,
                "support_strategy": state.support_strategy.model_dump() if state.support_strategy else None
            }
        }
    
    def _create_error_response(
        self,
        state: AgentPipelineState,
        user_message: str
    ) -> Dict[str, Any]:
        """
        Create an error response when pipeline fails.
        
        Args:
            state: Failed pipeline state
            user_message: Original user message
            
        Returns:
            Error response dictionary
        """
        fallback_response = (
            "I'm here to listen and support you. "
            "Thank you for sharing with me. "
            "Please feel free to continue when you're ready."
        )
        
        return {
            "response": fallback_response,
            "language": "en",
            "risk_level": "unknown",
            "safe_mode": True,
            "strategy": "supportive_presence",
            "processing_time_ms": self._calculate_processing_time(state),
            "error": state.error,
            "debug": None
        }
    
    def _calculate_processing_time(
        self,
        state: AgentPipelineState
    ) -> int:
        """
        Calculate total processing time in milliseconds.
        
        Args:
            state: Pipeline state
            
        Returns:
            Processing time in milliseconds
        """
        end_time = state.processing_complete or datetime.now()
        delta = end_time - state.processing_start
        return int(delta.total_seconds() * 1000)
