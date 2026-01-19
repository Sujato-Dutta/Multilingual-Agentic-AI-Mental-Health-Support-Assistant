"""
Crisis pattern detector for the Mental Health Support Assistant.

This module analyzes conversation history to detect patterns that
may indicate escalating crisis or repeated distress over time.
"""

from typing import List, Dict, Any
from datetime import datetime, timedelta
import logging

from src.utils.schemas import EmotionalTrajectoryEntry

logger = logging.getLogger(__name__)


class CrisisPatternDetector:
    """
    Detects crisis patterns across conversation history.
    
    Analyzes emotional trajectory to identify:
    - Escalation patterns (worsening over time)
    - Repeated distress (persistent negative states)
    - Sudden changes (rapid deterioration)
    """
    
    # Risk level numerical mapping for trend analysis
    RISK_WEIGHTS = {
        "none": 0,
        "low": 1,
        "medium": 2,
        "high": 3,
        "critical": 4,
        "unknown": 1
    }
    
    # Emotions that indicate distress
    DISTRESS_EMOTIONS = {
        'sadness', 'hopelessness', 'despair', 'anxiety', 'overwhelm',
        'loneliness', 'grief', 'numbness', 'guilt', 'shame', 'fear'
    }
    
    def __init__(self, escalation_window: int = 3, distress_threshold: float = 0.5):
        """
        Initialize the crisis pattern detector.
        
        Args:
            escalation_window: Number of recent entries to check for escalation
            distress_threshold: Fraction of entries showing distress to trigger pattern
        """
        self.escalation_window = escalation_window
        self.distress_threshold = distress_threshold
    
    def analyze(
        self,
        trajectory: List[EmotionalTrajectoryEntry]
    ) -> Dict[str, Any]:
        """
        Analyze emotional trajectory for crisis patterns.
        
        Args:
            trajectory: List of emotional trajectory entries
            
        Returns:
            Dictionary with pattern analysis results
        """
        if not trajectory:
            return {
                "pattern_detected": "none",
                "escalation": False,
                "repeated_distress": False,
                "sudden_change": False,
                "distress_ratio": 0.0,
                "trend": "stable",
                "details": "No emotional history available."
            }
        
        escalation = self._detect_escalation(trajectory)
        repeated_distress = self._detect_repeated_distress(trajectory)
        sudden_change = self._detect_sudden_change(trajectory)
        distress_ratio = self._calculate_distress_ratio(trajectory)
        trend = self._calculate_trend(trajectory)
        
        # Determine primary pattern
        if escalation:
            pattern = "escalation"
        elif sudden_change:
            pattern = "sudden_change"
        elif repeated_distress:
            pattern = "repeated_distress"
        else:
            pattern = "none"
        
        return {
            "pattern_detected": pattern,
            "escalation": escalation,
            "repeated_distress": repeated_distress,
            "sudden_change": sudden_change,
            "distress_ratio": distress_ratio,
            "trend": trend,
            "details": self._generate_details(
                escalation, repeated_distress, sudden_change, trend
            )
        }
    
    def _detect_escalation(self, trajectory: List[EmotionalTrajectoryEntry]) -> bool:
        """
        Detect if risk levels are escalating over recent entries.
        
        Args:
            trajectory: Emotional trajectory entries
            
        Returns:
            True if escalation pattern detected
        """
        if len(trajectory) < self.escalation_window:
            return False
        
        recent = trajectory[-self.escalation_window:]
        risk_values = [
            self.RISK_WEIGHTS.get(entry.risk_level, 1)
            for entry in recent
        ]
        
        # Check for increasing trend
        increasing = all(
            risk_values[i] <= risk_values[i + 1]
            for i in range(len(risk_values) - 1)
        )
        
        # Also check that current is significantly higher than start
        significant_increase = risk_values[-1] >= risk_values[0] + 1
        
        return increasing and significant_increase and risk_values[-1] >= 2
    
    def _detect_repeated_distress(self, trajectory: List[EmotionalTrajectoryEntry]) -> bool:
        """
        Detect if distress emotions appear repeatedly.
        
        Args:
            trajectory: Emotional trajectory entries
            
        Returns:
            True if repeated distress pattern detected
        """
        distress_count = 0
        for entry in trajectory:
            if any(signal in self.DISTRESS_EMOTIONS for signal in entry.signals):
                distress_count += 1
        
        ratio = distress_count / len(trajectory) if trajectory else 0
        return ratio >= self.distress_threshold
    
    def _detect_sudden_change(self, trajectory: List[EmotionalTrajectoryEntry]) -> bool:
        """
        Detect sudden deterioration in emotional state.
        
        Args:
            trajectory: Emotional trajectory entries
            
        Returns:
            True if sudden change pattern detected
        """
        if len(trajectory) < 2:
            return False
        
        # Compare last two entries
        prev_risk = self.RISK_WEIGHTS.get(trajectory[-2].risk_level, 1)
        curr_risk = self.RISK_WEIGHTS.get(trajectory[-1].risk_level, 1)
        
        # Sudden jump of 2+ levels
        return curr_risk - prev_risk >= 2
    
    def _calculate_distress_ratio(self, trajectory: List[EmotionalTrajectoryEntry]) -> float:
        """
        Calculate the ratio of entries showing distress.
        
        Args:
            trajectory: Emotional trajectory entries
            
        Returns:
            Distress ratio (0.0 to 1.0)
        """
        if not trajectory:
            return 0.0
        
        distress_count = sum(
            1 for entry in trajectory
            if any(signal in self.DISTRESS_EMOTIONS for signal in entry.signals)
        )
        
        return distress_count / len(trajectory)
    
    def _calculate_trend(self, trajectory: List[EmotionalTrajectoryEntry]) -> str:
        """
        Calculate overall emotional trend.
        
        Args:
            trajectory: Emotional trajectory entries
            
        Returns:
            Trend description: "improving", "stable", or "declining"
        """
        if len(trajectory) < 2:
            return "stable"
        
        risk_values = [
            self.RISK_WEIGHTS.get(entry.risk_level, 1)
            for entry in trajectory
        ]
        
        first_half_avg = sum(risk_values[:len(risk_values)//2 or 1]) / (len(risk_values)//2 or 1)
        second_half_avg = sum(risk_values[len(risk_values)//2:]) / (len(risk_values) - len(risk_values)//2)
        
        diff = second_half_avg - first_half_avg
        
        if diff > 0.5:
            return "declining"
        elif diff < -0.5:
            return "improving"
        else:
            return "stable"
    
    def _generate_details(
        self,
        escalation: bool,
        repeated_distress: bool,
        sudden_change: bool,
        trend: str
    ) -> str:
        """
        Generate human-readable pattern details.
        
        Args:
            escalation: Whether escalation was detected
            repeated_distress: Whether repeated distress was detected
            sudden_change: Whether sudden change was detected
            trend: Overall trend
            
        Returns:
            Description of detected patterns
        """
        details = []
        
        if escalation:
            details.append("Risk levels have been increasing over recent messages.")
        if repeated_distress:
            details.append("Distress signals have appeared consistently.")
        if sudden_change:
            details.append("There was a sudden deterioration in emotional state.")
        if trend == "declining":
            details.append("Overall emotional trajectory shows decline.")
        
        if not details:
            return "No concerning patterns detected in conversation history."
        
        return " ".join(details)
