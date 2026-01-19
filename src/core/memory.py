"""
Conversation memory management for the Mental Health Support Assistant.

This module implements short-term memory for maintaining conversation context
and tracking emotional trajectory across turns.
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
import logging

from src.utils.schemas import ConversationMessage, EmotionalTrajectoryEntry

logger = logging.getLogger(__name__)


class ConversationMemory:
    """
    Manages conversation history and emotional trajectory.
    
    Implements short-term memory with:
    - Last N conversation turns
    - Emotional trajectory tracking
    - Pattern detection support
    """
    
    def __init__(self, max_turns: int = 10, max_trajectory: int = 5):
        """
        Initialize conversation memory.
        
        Args:
            max_turns: Maximum number of conversation turns to retain
            max_trajectory: Maximum emotional states to track
        """
        self.max_turns = max_turns
        self.max_trajectory = max_trajectory
        self.messages: List[ConversationMessage] = []
        self.emotional_trajectory: List[EmotionalTrajectoryEntry] = []
        self.session_start = datetime.now()
        self.total_messages = 0
        
        logger.info(
            f"ConversationMemory initialized with max_turns={max_turns}, "
            f"max_trajectory={max_trajectory}"
        )
    
    def add_user_message(
        self,
        content: str,
        language: Optional[str] = None,
        emotional_signals: Optional[List[str]] = None
    ) -> None:
        """
        Add a user message to the conversation history.
        
        Args:
            content: Message content
            language: Detected language code
            emotional_signals: Detected emotional signals
        """
        message = ConversationMessage(
            role="user",
            content=content,
            language=language,
            emotional_signals=emotional_signals
        )
        self._add_message(message)
        
        # Update emotional trajectory
        if emotional_signals:
            self._update_emotional_trajectory(
                signals=emotional_signals,
                risk_level="unknown",
                message_summary=content[:100]
            )
    
    def add_assistant_message(self, content: str) -> None:
        """
        Add an assistant message to the conversation history.
        
        Args:
            content: Message content
        """
        message = ConversationMessage(
            role="assistant",
            content=content
        )
        self._add_message(message)
    
    def _add_message(self, message: ConversationMessage) -> None:
        """
        Internal method to add a message and maintain size limits.
        
        Args:
            message: Message to add
        """
        self.messages.append(message)
        self.total_messages += 1
        
        # Trim to max size
        if len(self.messages) > self.max_turns * 2:
            # Keep at least the first message for context
            self.messages = self.messages[-(self.max_turns * 2):]
        
        logger.debug(f"Added {message.role} message. Total: {len(self.messages)}")
    
    def _update_emotional_trajectory(
        self,
        signals: List[str],
        risk_level: str,
        message_summary: str
    ) -> None:
        """
        Update the emotional trajectory with new signals.
        
        Args:
            signals: List of emotional signals
            risk_level: Current risk assessment
            message_summary: Brief summary of the message
        """
        entry = EmotionalTrajectoryEntry(
            timestamp=datetime.now(),
            signals=signals,
            risk_level=risk_level,
            message_summary=message_summary
        )
        self.emotional_trajectory.append(entry)
        
        # Trim to max size
        if len(self.emotional_trajectory) > self.max_trajectory:
            self.emotional_trajectory = self.emotional_trajectory[-self.max_trajectory:]
    
    def update_risk_level(self, risk_level: str) -> None:
        """
        Update the risk level of the most recent trajectory entry.
        
        Args:
            risk_level: New risk level
        """
        if self.emotional_trajectory:
            self.emotional_trajectory[-1].risk_level = risk_level
    
    def get_conversation_history(self) -> List[ConversationMessage]:
        """
        Get the current conversation history.
        
        Returns:
            List of conversation messages
        """
        return self.messages.copy()
    
    def get_emotional_trajectory(self) -> List[str]:
        """
        Get a simplified emotional trajectory for analysis.
        
        Returns:
            List of primary emotional signals over time
        """
        trajectory = []
        for entry in self.emotional_trajectory:
            if entry.signals:
                # Take the first/primary signal
                trajectory.append(entry.signals[0])
        return trajectory
    
    def get_recent_risk_levels(self) -> List[str]:
        """
        Get recent risk levels for pattern detection.
        
        Returns:
            List of risk levels
        """
        return [entry.risk_level for entry in self.emotional_trajectory]
    
    def detect_escalation_pattern(self) -> bool:
        """
        Detect if there's an escalation pattern in recent messages.
        
        Returns:
            True if escalation pattern detected
        """
        risk_levels = self.get_recent_risk_levels()
        if len(risk_levels) < 3:
            return False
        
        # Simple escalation detection: risk levels increasing
        risk_order = {"none": 0, "low": 1, "medium": 2, "high": 3, "critical": 4, "unknown": 1}
        recent = [risk_order.get(r, 1) for r in risk_levels[-3:]]
        
        return recent[-1] > recent[0] and recent[-1] >= 2
    
    def detect_repeated_distress(self) -> bool:
        """
        Detect if there's a pattern of repeated distress.
        
        Returns:
            True if repeated distress pattern detected
        """
        distress_signals = {"sadness", "hopelessness", "despair", "anxiety", "overwhelm"}
        distress_count = 0
        
        for entry in self.emotional_trajectory:
            if any(signal in distress_signals for signal in entry.signals):
                distress_count += 1
        
        # More than half of recent entries show distress
        return distress_count >= len(self.emotional_trajectory) / 2 if self.emotional_trajectory else False
    
    def get_session_summary(self) -> Dict[str, Any]:
        """
        Get a summary of the current session.
        
        Returns:
            Dictionary with session statistics
        """
        return {
            "session_start": self.session_start.isoformat(),
            "total_messages": self.total_messages,
            "current_history_size": len(self.messages),
            "emotional_trajectory_size": len(self.emotional_trajectory),
            "escalation_detected": self.detect_escalation_pattern(),
            "repeated_distress": self.detect_repeated_distress()
        }
    
    def clear(self) -> None:
        """Clear all conversation history and reset memory."""
        self.messages = []
        self.emotional_trajectory = []
        self.session_start = datetime.now()
        self.total_messages = 0
        logger.info("Conversation memory cleared")
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Serialize memory state to dictionary.
        
        Returns:
            Dictionary representation of memory state
        """
        return {
            "messages": [
                {
                    "role": m.role,
                    "content": m.content,
                    "timestamp": m.timestamp.isoformat(),
                    "language": m.language,
                    "emotional_signals": m.emotional_signals
                }
                for m in self.messages
            ],
            "emotional_trajectory": [
                {
                    "timestamp": e.timestamp.isoformat(),
                    "signals": e.signals,
                    "risk_level": e.risk_level,
                    "message_summary": e.message_summary
                }
                for e in self.emotional_trajectory
            ],
            "session_start": self.session_start.isoformat(),
            "total_messages": self.total_messages
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ConversationMemory":
        """
        Deserialize memory from dictionary.
        
        Args:
            data: Dictionary representation of memory state
            
        Returns:
            ConversationMemory instance
        """
        memory = cls()
        
        for msg_data in data.get("messages", []):
            msg = ConversationMessage(
                role=msg_data["role"],
                content=msg_data["content"],
                timestamp=datetime.fromisoformat(msg_data["timestamp"]),
                language=msg_data.get("language"),
                emotional_signals=msg_data.get("emotional_signals")
            )
            memory.messages.append(msg)
        
        for traj_data in data.get("emotional_trajectory", []):
            entry = EmotionalTrajectoryEntry(
                timestamp=datetime.fromisoformat(traj_data["timestamp"]),
                signals=traj_data["signals"],
                risk_level=traj_data["risk_level"],
                message_summary=traj_data["message_summary"]
            )
            memory.emotional_trajectory.append(entry)
        
        memory.session_start = datetime.fromisoformat(data.get("session_start", datetime.now().isoformat()))
        memory.total_messages = data.get("total_messages", len(memory.messages))
        
        return memory
