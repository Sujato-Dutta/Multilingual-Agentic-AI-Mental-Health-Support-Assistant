"""
Streamlit application for the Multilingual Mental Health Support Assistant.

This is the main entry point for the application, providing a professional
chat interface for mental health support conversations.
"""

import streamlit as st
from datetime import datetime
import logging
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.core.orchestrator import AgentOrchestrator
from src.core.memory import ConversationMemory
from config.settings import get_settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Mental Health Support Assistant",
    page_icon="💚",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Load custom CSS
def load_css():
    """Load custom CSS for styling."""
    css = """
    <style>
    /* Main container styling */
    .main {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #1a1a2e 100%);
        min-height: 100vh;
    }
    
    /* Header styling */
    .header-container {
        text-align: center;
        padding: 2rem 0;
        margin-bottom: 1rem;
    }
    
    .header-title {
        font-size: 2.2rem;
        font-weight: 700;
        background: linear-gradient(90deg, #00d4aa, #7c3aed);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.5rem;
    }
    
    .header-subtitle {
        color: #a0aec0;
        font-size: 1rem;
        font-weight: 400;
    }
    
    /* Chat container */
    .chat-container {
        max-width: 800px;
        margin: 0 auto;
        padding: 0 1rem;
    }
    
    /* Message styling */
    .stChatMessage {
        background: rgba(255, 255, 255, 0.03);
        border-radius: 16px;
        padding: 1rem;
        margin: 0.5rem 0;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* User message */
    [data-testid="stChatMessageContent"] {
        font-size: 1rem;
        line-height: 1.6;
    }
    
    /* Input styling */
    .stChatInput {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .stChatInput input {
        color: white;
        font-size: 1rem;
    }
    
    /* Sidebar styling */
    .sidebar-content {
        padding: 1rem;
    }
    
    .sidebar-section {
        background: rgba(255, 255, 255, 0.03);
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 1rem;
    }
    
    .sidebar-title {
        font-size: 0.9rem;
        font-weight: 600;
        color: #00d4aa;
        margin-bottom: 0.5rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Status indicators */
    .status-indicator {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 500;
    }
    
    .status-safe {
        background: rgba(0, 212, 170, 0.15);
        color: #00d4aa;
    }
    
    .status-caution {
        background: rgba(255, 193, 7, 0.15);
        color: #ffc107;
    }
    
    /* Disclaimer styling */
    .disclaimer {
        background: rgba(124, 58, 237, 0.1);
        border-left: 3px solid #7c3aed;
        padding: 1rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
        font-size: 0.85rem;
        color: #a0aec0;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 6px;
        height: 6px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.05);
    }
    
    ::-webkit-scrollbar-thumb {
        background: rgba(255, 255, 255, 0.2);
        border-radius: 3px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(255, 255, 255, 0.3);
    }
    
    /* Button styling */
    .stButton button {
        background: linear-gradient(90deg, #00d4aa, #00b894);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 212, 170, 0.3);
    }
    
    /* Welcome message */
    .welcome-container {
        text-align: center;
        padding: 3rem 2rem;
        background: rgba(255, 255, 255, 0.02);
        border-radius: 16px;
        margin: 2rem 0;
    }
    
    .welcome-icon {
        font-size: 3rem;
        margin-bottom: 1rem;
    }
    
    .welcome-text {
        color: #e2e8f0;
        font-size: 1.1rem;
        line-height: 1.8;
        max-width: 500px;
        margin: 0 auto;
    }
    
    /* Subtle animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .chat-message-animate {
        animation: fadeIn 0.3s ease-out;
    }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables."""
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    if 'memory' not in st.session_state:
        settings = get_settings()
        st.session_state.memory = ConversationMemory(
            max_turns=settings.max_history_turns,
            max_trajectory=settings.max_emotional_trajectory
        )
    
    if 'orchestrator' not in st.session_state:
        try:
            st.session_state.orchestrator = AgentOrchestrator()
            st.session_state.initialized = True
        except Exception as e:
            st.session_state.initialized = False
            st.session_state.init_error = str(e)
    
    if 'session_id' not in st.session_state:
        st.session_state.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")


def render_header():
    """Render the application header."""
    st.markdown("""
    <div class="header-container">
        <div class="header-title">💚 Mental Health Support Assistant</div>
        <div class="header-subtitle">A safe space to share and find support</div>
    </div>
    """, unsafe_allow_html=True)


def render_disclaimer():
    """Render the disclaimer notice."""
    st.markdown("""
    <div class="disclaimer">
        <strong>Important:</strong> This is an AI assistant for emotional support and wellbeing, 
        not a substitute for professional mental health care. If you're experiencing a crisis, 
        please reach out to a mental health professional or crisis helpline in your area.
    </div>
    """, unsafe_allow_html=True)


def render_welcome():
    """Render the welcome message for new sessions."""
    st.markdown("""
    <div class="welcome-container">
        <div class="welcome-icon">🌱</div>
        <div class="welcome-text">
            Welcome. This is a safe and supportive space where you can share 
            what's on your mind. I'm here to listen and support you through 
            whatever you're experiencing.
            <br><br>
            Feel free to express yourself in English, Hindi, Telugu, or Bengali.
            <br><br>
            How are you feeling today?
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_sidebar():
    """Render the sidebar with session info and controls."""
    with st.sidebar:
        st.markdown('<div class="sidebar-content">', unsafe_allow_html=True)
        
        # Session info
        st.markdown("""
        <div class="sidebar-section">
            <div class="sidebar-title">Session</div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.session_state.messages:
            message_count = len([m for m in st.session_state.messages if m["role"] == "user"])
            st.caption(f"Messages: {message_count}")
        
        # Languages supported
        st.markdown("""
        <div class="sidebar-section">
            <div class="sidebar-title">Languages</div>
            <p style="color: #a0aec0; font-size: 0.85rem;">
                🇬🇧 English<br>
                🇮🇳 हिंदी (Hindi)<br>
                🇮🇳 తెలుగు (Telugu)<br>
                🇮🇳 বাংলা (Bengali)
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # New conversation button
        if st.button("🔄 New Conversation", use_container_width=True):
            st.session_state.messages = []
            st.session_state.memory.clear()
            st.session_state.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)


def process_user_input(user_input: str) -> dict:
    """
    Process user input through the agent pipeline.
    
    Args:
        user_input: The user's message
        
    Returns:
        Response dictionary from the orchestrator
    """
    try:
        response = st.session_state.orchestrator.process_message(
            user_message=user_input,
            memory=st.session_state.memory
        )
        return response
    except Exception as e:
        logger.error(f"Error processing message: {e}")
        return {
            "response": "I'm here to listen and support you. Please feel free to continue sharing.",
            "language": "en",
            "risk_level": "unknown",
            "safe_mode": True,
            "error": str(e)
        }


def main():
    """Main application entry point."""
    # Load CSS
    load_css()
    
    # Initialize session state
    initialize_session_state()
    
    # Check initialization
    if not st.session_state.get('initialized', False):
        st.error(f"⚠️ Configuration Error: {st.session_state.get('init_error', 'Unknown error')}")
        st.info("Please ensure GROQ_API_KEY is set in your environment or .env file.")
        st.stop()
    
    # Render header
    render_header()
    
    # Render sidebar
    render_sidebar()
    
    # Render disclaimer
    render_disclaimer()
    
    # Show welcome message for new sessions
    if not st.session_state.messages:
        render_welcome()
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if user_input := st.chat_input("Share what's on your mind..."):
        # Add user message to chat
        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })
        
        with st.chat_message("user"):
            st.markdown(user_input)
        
        # Process and display response
        with st.chat_message("assistant"):
            with st.spinner(""):
                response = process_user_input(user_input)
                response_text = response.get("response", "I'm here to listen.")
            
            st.markdown(response_text)
        
        # Add assistant response to chat
        st.session_state.messages.append({
            "role": "assistant",
            "content": response_text
        })


if __name__ == "__main__":
    main()
