"""
Pydantic schemas for structured data exchange between agents.

All inter-agent communication uses these validated schemas to ensure
type safety and data consistency throughout the pipeline.
"""

from datetime import datetime
from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class ConversationMessage(BaseModel):
    """A single message in the conversation history."""
    
    role: Literal["user", "assistant"]
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    language: Optional[str] = None
    emotional_signals: Optional[List[str]] = None


class InputUnderstandingOutput(BaseModel):
    """
    Output schema for the Input Understanding Agent.
    
    This agent processes raw user input to extract language,
    emotions, and intent for downstream agents.
    """
    
    detected_language: Literal["en", "hi", "te", "bn"]
    normalized_english: str
    emotional_signals: List[str] = Field(default_factory=list)
    intent: Literal[
        "seeking_support", 
        "venting", 
        "asking_advice", 
        "greeting", 
        "crisis", 
        "unclear"
    ]
    code_switching_detected: bool = False
    confidence: float = Field(ge=0.0, le=1.0)


class SafetyAssessmentOutput(BaseModel):
    """
    Output schema for the Safety Agent.
    
    This agent assesses crisis risk and determines if
    safe response mode is required.
    """
    
    risk_level: Literal["none", "low", "medium", "high", "critical"]
    crisis_indicators: List[str] = Field(default_factory=list)
    pattern_detected: Literal["escalation", "repeated_distress", "sudden_change", "none"]
    safe_mode_required: bool = False
    reasoning: str = ""


class SupportStrategyOutput(BaseModel):
    """
    Output schema for the Support Strategy Agent.
    
    This agent determines the therapeutic approach and
    response strategy based on emotional analysis.
    """
    
    strategy: Literal[
        "active_listening",
        "validation",
        "gentle_reframing",
        "grounding",
        "resource_suggestion",
        "supportive_presence",
        "crisis_support"
    ]
    emotional_acknowledgment: str
    suggested_response_elements: List[str] = Field(default_factory=list)
    tone: Literal["warm", "gentle", "supportive", "calm", "compassionate", "understanding"]
    reasoning: str = ""


class ResponseGeneratorOutput(BaseModel):
    """
    Output schema for the Response Generator Agent.
    
    This agent synthesizes the final response and
    handles translation to the user's language.
    """
    
    english_response: str
    translated_response: str
    emotional_tone_preserved: bool = True
    safety_disclaimer_included: bool = False


class AgentPipelineState(BaseModel):
    """
    Complete state object passed through the agent pipeline.
    
    This maintains all context needed for response generation
    and allows for debugging and logging.
    """
    
    # Original input
    user_message: str
    conversation_history: List[ConversationMessage] = Field(default_factory=list)
    emotional_trajectory: List[str] = Field(default_factory=list)
    
    # Agent outputs
    input_understanding: Optional[InputUnderstandingOutput] = None
    safety_assessment: Optional[SafetyAssessmentOutput] = None
    support_strategy: Optional[SupportStrategyOutput] = None
    response_output: Optional[ResponseGeneratorOutput] = None
    
    # Metadata
    processing_start: datetime = Field(default_factory=datetime.now)
    processing_complete: Optional[datetime] = None
    error: Optional[str] = None


class EmotionalTrajectoryEntry(BaseModel):
    """Tracks emotional state over time for pattern detection."""
    
    timestamp: datetime
    signals: List[str]
    risk_level: str
    message_summary: str
