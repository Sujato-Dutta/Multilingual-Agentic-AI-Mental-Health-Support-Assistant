"""
Crisis resources for the Mental Health Support Assistant.

This module provides culturally appropriate crisis resources and
support information for each supported language.
"""

from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class CrisisResources:
    """
    Manages crisis resources and support information.
    
    Provides language-specific resources for crisis situations,
    including general support messaging and external resource references.
    """
    
    # General support messages by language
    SUPPORT_MESSAGES: Dict[str, Dict[str, str]] = {
        "en": {
            "acknowledgment": "I hear you, and I want you to know that what you're feeling matters.",
            "courage": "It takes courage to share these feelings, and I'm glad you did.",
            "not_alone": "You don't have to go through this alone.",
            "support_available": "There are people who care and want to help.",
            "reach_out": "Please consider reaching out to someone you trust.",
            "disclaimer": "I'm an AI assistant focused on emotional support. For professional mental health care, please connect with a qualified mental health professional."
        },
        "hi": {
            "acknowledgment": "मैं आपकी बात सुन रहा/रही हूं, और मैं चाहता/चाहती हूं कि आपको पता चले कि आप जो महसूस कर रहे हैं वह मायने रखता है।",
            "courage": "इन भावनाओं को साझा करने में साहस लगता है, और मुझे खुशी है कि आपने ऐसा किया।",
            "not_alone": "आपको इससे अकेले नहीं गुजरना है।",
            "support_available": "ऐसे लोग हैं जो आपकी परवाह करते हैं और मदद करना चाहते हैं।",
            "reach_out": "कृपया किसी ऐसे व्यक्ति से संपर्क करने पर विचार करें जिस पर आप भरोसा करते हैं।",
            "disclaimer": "मैं भावनात्मक सहायता पर केंद्रित एक AI सहायक हूं। पेशेवर मानसिक स्वास्थ्य देखभाल के लिए, कृपया किसी योग्य मानसिक स्वास्थ्य पेशेवर से संपर्क करें।"
        },
        "te": {
            "acknowledgment": "నేను మీ మాట వింటున్నాను, మీరు ఏమి అనుభవిస్తున్నారో అది ముఖ్యమని మీకు తెలియజేయాలనుకుంటున్నాను.",
            "courage": "ఈ భావాలను పంచుకోవడానికి ధైర్యం అవసరం, మీరు అలా చేసినందుకు నాకు సంతోషంగా ఉంది.",
            "not_alone": "మీరు దీని గుండా ఒంటరిగా వెళ్ళవలసిన అవసరం లేదు.",
            "support_available": "మీ గురించి శ్రద్ధ వహించే మరియు సహాయం చేయాలనుకునే వ్యక్తులు ఉన్నారు.",
            "reach_out": "దయచేసి మీరు నమ్మే ఎవరినైనా సంప్రదించడాన్ని పరిగణించండి.",
            "disclaimer": "నేను భావోద్వేగ మద్దతుపై దృష్టి సారించిన AI సహాయకుడిని. వృత్తిపరమైన మానసిక ఆరోగ్య సంరక్షణ కోసం, దయచేసి అర్హత కలిగిన మానసిక ఆరోగ్య నిపుణుడిని సంప్రదించండి."
        },
        "bn": {
            "acknowledgment": "আমি আপনার কথা শুনছি, এবং আমি চাই আপনি জানুন যে আপনি যা অনুভব করছেন তা গুরুত্বপূর্ণ।",
            "courage": "এই অনুভূতিগুলো শেয়ার করতে সাহস লাগে, এবং আমি খুশি যে আপনি তা করেছেন।",
            "not_alone": "আপনাকে একা এর মধ্য দিয়ে যেতে হবে না।",
            "support_available": "এমন মানুষ আছে যারা আপনার যত্ন নেয় এবং সাহায্য করতে চায়।",
            "reach_out": "অনুগ্রহ করে আপনি যাকে বিশ্বাস করেন তার কাছে পৌঁছানোর কথা বিবেচনা করুন।",
            "disclaimer": "আমি একটি AI সহকারী যা আবেগজনিত সমর্থনে মনোযোগ দেয়। পেশাদার মানসিক স্বাস্থ্য পরিচর্যার জন্য, অনুগ্রহ করে একজন যোগ্য মানসিক স্বাস্থ্য পেশাদারের সাথে যোগাযোগ করুন।"
        }
    }
    
    # Gentle prompts to encourage professional help
    PROFESSIONAL_HELP_PROMPTS: Dict[str, str] = {
        "en": "Talking to a mental health professional can really help. They're trained to support people through difficult times.",
        "hi": "मानसिक स्वास्थ्य पेशेवर से बात करना वास्तव में मदद कर सकता है। वे कठिन समय में लोगों का समर्थन करने के लिए प्रशिक्षित हैं।",
        "te": "మానసిక ఆరోగ్య నిపుణుడితో మాట్లాడడం నిజంగా సహాయపడుతుంది. కష్ట సమయాల్లో ప్రజలకు మద్దతు ఇవ్వడానికి వారికి శిక్షణ ఇవ్వబడింది.",
        "bn": "একজন মানসিক স্বাস্থ্য পেশাদারের সাথে কথা বলা সত্যিই সাহায্য করতে পারে। তারা কঠিন সময়ে মানুষদের সমর্থন করার জন্য প্রশিক্ষিত।"
    }
    
    @classmethod
    def get_support_message(cls, language: str, message_type: str) -> str:
        """
        Get a support message in the specified language.
        
        Args:
            language: Language code (en, hi, te, bn)
            message_type: Type of message (acknowledgment, courage, etc.)
            
        Returns:
            Support message in the requested language
        """
        lang_messages = cls.SUPPORT_MESSAGES.get(language, cls.SUPPORT_MESSAGES["en"])
        return lang_messages.get(message_type, "")
    
    @classmethod
    def get_crisis_response(cls, language: str) -> str:
        """
        Get a complete crisis response in the specified language.
        
        Args:
            language: Language code (en, hi, te, bn)
            
        Returns:
            Complete crisis response message
        """
        lang_messages = cls.SUPPORT_MESSAGES.get(language, cls.SUPPORT_MESSAGES["en"])
        
        parts = [
            lang_messages.get("acknowledgment", ""),
            lang_messages.get("courage", ""),
            "",
            lang_messages.get("not_alone", ""),
            lang_messages.get("support_available", ""),
            lang_messages.get("reach_out", ""),
            "",
            f"({lang_messages.get('disclaimer', '')})"
        ]
        
        return "\n".join(parts)
    
    @classmethod
    def get_professional_help_prompt(cls, language: str) -> str:
        """
        Get a gentle prompt encouraging professional help.
        
        Args:
            language: Language code (en, hi, te, bn)
            
        Returns:
            Professional help prompt message
        """
        return cls.PROFESSIONAL_HELP_PROMPTS.get(
            language, 
            cls.PROFESSIONAL_HELP_PROMPTS["en"]
        )
    
    @classmethod
    def get_all_support_messages(cls, language: str) -> Dict[str, str]:
        """
        Get all support messages for a language.
        
        Args:
            language: Language code (en, hi, te, bn)
            
        Returns:
            Dictionary of all support messages
        """
        return cls.SUPPORT_MESSAGES.get(
            language, 
            cls.SUPPORT_MESSAGES["en"]
        ).copy()
