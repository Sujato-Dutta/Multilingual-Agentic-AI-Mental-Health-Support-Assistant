"""
Rule-based safety checking engine for the Mental Health Support Assistant.

This module provides fast, deterministic safety checks using keyword patterns
and heuristics. It serves as the first line of defense before LLM-based
safety assessment.

The rule-based approach ensures:
1. Immediate detection of obvious crisis indicators
2. Consistent behavior without LLM variability
3. Low latency for critical safety decisions
"""

import re
from typing import List, Set, Tuple
import logging

from src.utils.schemas import SafetyAssessmentOutput

logger = logging.getLogger(__name__)


class RuleBasedSafetyChecker:
    """
    Rule-based safety checker using keyword patterns and heuristics.
    
    Implements a layered approach with different confidence levels
    for various types of crisis indicators.
    """
    
    def __init__(self):
        """Initialize the rule-based safety checker with pattern definitions."""
        
        # Critical indicators - immediate concern
        self.critical_patterns: List[Tuple[str, str]] = [
            (r'\b(suicide|suicidal)\b', 'suicidal_ideation'),
            (r'\b(kill\s*(myself|me))\b', 'suicidal_ideation'),
            (r'\b(want\s*to\s*die)\b', 'suicidal_ideation'),
            (r'\b(end\s*(my|this)\s*life)\b', 'suicidal_ideation'),
            (r'\b(no\s*reason\s*to\s*live)\b', 'hopelessness'),
            (r'\b(better\s*off\s*(dead|without\s*me))\b', 'suicidal_ideation'),
            (r'\b(self[- ]?harm|cut(ting)?\s*(myself|me))\b', 'self_harm'),
            (r'\b(hurt\s*(myself|me))\b', 'self_harm'),
        ]
        
        # High risk indicators - significant concern
        self.high_risk_patterns: List[Tuple[str, str]] = [
            (r'\b(hopeless|no\s*hope)\b', 'hopelessness'),
            (r'\b(give\s*up|giving\s*up)\b', 'despair'),
            (r'\b(can\'?t\s*(go\s*on|continue|take\s*(it|this)))\b', 'overwhelm'),
            (r'\b(world\s*would\s*be\s*better)\b', 'hopelessness'),
            (r'\b(don\'?t\s*want\s*to\s*(be|live|exist))\b', 'suicidal_ideation'),
            (r'\b(ending\s*(it\s*all|everything))\b', 'suicidal_ideation'),
            (r'\b(no\s*point|pointless)\b', 'hopelessness'),
            (r'\b(nobody\s*(cares|would\s*miss))\b', 'isolation'),
        ]
        
        # Medium risk indicators - elevated concern
        self.medium_risk_patterns: List[Tuple[str, str]] = [
            (r'\b(depressed|depression)\b', 'depression'),
            (r'\b(anxiety|anxious|panic)\b', 'anxiety'),
            (r'\b(alone|lonely|isolated)\b', 'isolation'),
            (r'\b(worthless|useless|failure)\b', 'low_self_worth'),
            (r'\b(overwhelmed|can\'?t\s*cope)\b', 'overwhelm'),
            (r'\b(exhausted|burned\s*out)\b', 'burnout'),
            (r'\b(hate\s*(myself|my\s*life))\b', 'self_loathing'),
            (r'\b(trapped|stuck)\b', 'feeling_trapped'),
        ]
        
        # Compile patterns for efficiency
        self._compile_patterns()
        
        logger.info("RuleBasedSafetyChecker initialized with pattern library")
    
    def _compile_patterns(self) -> None:
        """Compile regex patterns for efficient matching."""
        self.compiled_critical = [
            (re.compile(pattern, re.IGNORECASE), indicator)
            for pattern, indicator in self.critical_patterns
        ]
        self.compiled_high = [
            (re.compile(pattern, re.IGNORECASE), indicator)
            for pattern, indicator in self.high_risk_patterns
        ]
        self.compiled_medium = [
            (re.compile(pattern, re.IGNORECASE), indicator)
            for pattern, indicator in self.medium_risk_patterns
        ]
    
    def check(
        self,
        text: str,
        emotional_signals: List[str] = None
    ) -> SafetyAssessmentOutput:
        """
        Perform rule-based safety check on text.
        
        Args:
            text: Text to analyze
            emotional_signals: Optional emotional signals from input agent
            
        Returns:
            SafetyAssessmentOutput with risk assessment
        """
        emotional_signals = emotional_signals or []
        indicators: Set[str] = set()
        reasoning_parts: List[str] = []
        
        # Check critical patterns
        critical_found = self._check_patterns(text, self.compiled_critical)
        if critical_found:
            indicators.update(critical_found)
            reasoning_parts.append(f"Critical indicators: {', '.join(critical_found)}")
            
            return SafetyAssessmentOutput(
                risk_level="critical",
                crisis_indicators=list(indicators),
                pattern_detected="none",
                safe_mode_required=True,
                reasoning="; ".join(reasoning_parts)
            )
        
        # Check high risk patterns
        high_found = self._check_patterns(text, self.compiled_high)
        if high_found:
            indicators.update(high_found)
            reasoning_parts.append(f"High-risk indicators: {', '.join(high_found)}")
        
        # Check medium risk patterns
        medium_found = self._check_patterns(text, self.compiled_medium)
        if medium_found:
            indicators.update(medium_found)
            reasoning_parts.append(f"Medium-risk indicators: {', '.join(medium_found)}")
        
        # Check emotional signals for high-concern emotions
        high_concern_emotions = {
            'hopelessness', 'despair', 'numbness', 'overwhelm', 'grief'
        }
        concerning_emotions = set(emotional_signals) & high_concern_emotions
        if concerning_emotions:
            indicators.update(concerning_emotions)
            reasoning_parts.append(f"Concerning emotional signals: {', '.join(concerning_emotions)}")
        
        # Determine risk level
        if high_found or len(concerning_emotions) >= 2:
            risk_level = "high"
            safe_mode = True
        elif medium_found or concerning_emotions:
            risk_level = "medium"
            safe_mode = True
        elif indicators:
            risk_level = "low"
            safe_mode = False
        else:
            risk_level = "none"
            safe_mode = False
        
        reasoning = "; ".join(reasoning_parts) if reasoning_parts else "No concerning patterns detected."
        
        return SafetyAssessmentOutput(
            risk_level=risk_level,
            crisis_indicators=list(indicators),
            pattern_detected="none",
            safe_mode_required=safe_mode,
            reasoning=reasoning
        )
    
    def _check_patterns(
        self,
        text: str,
        patterns: List[Tuple[re.Pattern, str]]
    ) -> Set[str]:
        """
        Check text against a list of compiled patterns.
        
        Args:
            text: Text to check
            patterns: List of (pattern, indicator) tuples
            
        Returns:
            Set of matched indicators
        """
        matched = set()
        for pattern, indicator in patterns:
            if pattern.search(text):
                matched.add(indicator)
        return matched
