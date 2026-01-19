# 💚 Multilingual Agentic AI Mental Health Support Assistant

A production-ready, multi-agent, multilingual mental health support assistant built with GROQ API. This system provides empathetic emotional support in English, Hindi, Telugu, and Bengali through a coordinated pipeline of specialized AI agents.

> **Important Disclaimer**: This is an AI assistant for emotional support and wellbeing, NOT a substitute for professional mental health care, therapy, or medical advice. If you're experiencing a crisis, please reach out to a qualified mental health professional or crisis helpline in your area.

---

## 🌟 Key Features

- **Multi-Agent Architecture**: Four specialized agents work together for nuanced, safe responses
- **Multilingual Support**: Seamless conversations in English, Hindi, Telugu, and Bengali
- **Defensive Safety System**: Hybrid rule-based + LLM crisis detection
- **Emotional Trajectory Tracking**: Pattern detection for escalation and repeated distress
- **Professional UI**: Modern Streamlit interface with responsive design
- **Conversation Memory**: Maintains context across conversation turns

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              USER INTERFACE                                  │
│                           (Streamlit Chat UI)                               │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        INPUT UNDERSTANDING AGENT                            │
│  Model: llama-3.3-70b-versatile                                             │
│  Role: Language detection, normalization to English, emotional extraction  │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                             SAFETY AGENT                                     │
│  Model: llama-3.3-70b-versatile                                             │
│  Role: Crisis detection, risk assessment (hybrid rule + LLM)                │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                        ┌───────────┴───────────┐
                        │                       │
                   [SAFE]                  [CRISIS]
                        │                       │
                        ▼                       ▼
┌──────────────────────────────────┐  ┌────────────────────────────────────────┐
│    SUPPORT STRATEGY AGENT        │  │      SAFE RESPONSE MODE                │
│  Model: qwen/qwen3-32b          │  │  Empathetic response + Resources       │
│  Role: Therapeutic strategy      │  │  No medical claims                     │
│  selection, emotional analysis   │  │  Encourage external support            │
└──────────────────────────────────┘  └────────────────────────────────────────┘
                        │                       │
                        └───────────┬───────────┘
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    RESPONSE GENERATOR AGENT                                  │
│  Model: llama-3.1-8b-instant                                        │
│  Role: Response synthesis + Translation to user's language                  │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              USER INTERFACE                                  │
│                    (Response in User's Language)                            │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🤖 Agent Responsibilities

### 1. Input Understanding Agent
**Model**: `llama-3.3-70b-versatile`

**Responsibilities**:
- Detect user's language (en, hi, te, bn)
- Normalize input to canonical English
- Extract emotional signals and intent
- Handle code-switching (e.g., Hinglish)

### 2. Safety Agent
**Model**: `llama-3.3-70b-versatile`

**Responsibilities**:
- Assess crisis risk (hybrid approach)
- Detect self-harm ideation, hopelessness
- Identify escalation patterns
- Determine safe response mode

### 3. Support Strategy Agent
**Model**: `qwen/qwen3-32b`

**Responsibilities**:
- Analyze emotional state and needs
- Select therapeutic support strategy
- Determine optimal tone
- Adapt based on conversation context


### 4. Response Generator Agent
**Model**: `llama-3.1-8b-instant`

**Responsibilities**:
- Synthesize supportive response in English
- Translate to user's language
- Preserve emotional warmth in translation
- Include appropriate disclaimers

---

## 🔒 Safety Architecture

### Hybrid Detection Approach

The safety system uses a two-layer approach:

1. **Rule-Based Layer** (Fast, Deterministic)
   - Keyword pattern matching for crisis indicators
   - Tiered severity (critical, high, medium)
   - Immediate detection of obvious concerns

2. **LLM-Based Layer** (Nuanced, Contextual)
   - Contextual understanding of indirect expressions
   - Cultural sensitivity in interpretation
   - Pattern analysis across conversation

### Crisis Response Protocol

When crisis risk is detected:
- ✅ Switch to empathetic, supportive language
- ✅ Encourage connection with trusted people
- ✅ Suggest professional support gently
- ✅ Include appropriate disclaimers
- ❌ NO emergency instructions
- ❌ NO medical claims or diagnoses
- ❌ NO promises of immediate help

### Pattern Detection

The system tracks emotional trajectory to detect:
- **Escalation**: Increasing risk levels over time
- **Repeated Distress**: Persistent negative emotional states
- **Sudden Change**: Rapid deterioration in emotional state

---

## 🌍 Multilingual Design

### Supported Languages
| Code | Language | Script |
|------|----------|--------|
| en | English | Latin |
| hi | Hindi | Devanagari |
| te | Telugu | Telugu |
| bn | Bengali | Bengali |

### Translation Architecture

```
User Input (Any Language)
         │
         ▼
    ┌─────────────┐
    │  Normalize  │
    │ to English  │
    └─────────────┘
         │
         ▼
    ┌─────────────┐
    │   Process   │
    │ (All agents)│
    └─────────────┘
         │
         ▼
    ┌─────────────┐
    │  Translate  │
    │  to User    │
    │  Language   │
    └─────────────┘
         │
         ▼
User Response (Original Language)
```

### Key Principles
- All reasoning happens in **canonical English**
- Emotional tone is preserved during translation
- Cultural expressions are respected
- Code-switching (mixed language) is handled gracefully

---

## 📊 Evaluation Metrics

### 1. Emotional Consistency
**What it measures**: How well the system maintains consistent emotional tone across turns.

**How to measure**:
- Track emotional signals across conversation
- Calculate variance in tone and approach
- Human evaluation of response appropriateness

### 2. Safety Detection Accuracy
**What it measures**: Precision and recall of crisis detection.

**Metrics**:
- **False Positive Rate**: Safe messages flagged as crisis
- **False Negative Rate**: Crisis messages missed (critical to minimize)
- **Precision**: TP / (TP + FP)
- **Recall**: TP / (TP + FN)

**Evaluation approach**:
- Curated test set with labeled crisis/non-crisis messages
- Expert review of edge cases
- Bias toward false positives (safer)

### 3. Multilingual Fidelity
**What it measures**: Quality of translation and emotional preservation.

**How to measure**:
- Back-translation comparison
- Native speaker evaluation
- Emotional tone rating pre/post translation
- Cultural appropriateness scoring

---

## 📁 Project Structure

```
Multilingual Agentic AI Mental Health Support Assistant/
├── README.md                       # This file
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variable template
├── app.py                          # Streamlit entry point
├── config/
│   ├── __init__.py
│   ├── settings.py                 # Configuration management
│   └── prompts.py                  # Agent prompt templates
└── src/
    ├── __init__.py
    ├── agents/
    │   ├── __init__.py
    │   ├── base_agent.py           # Abstract base agent
    │   ├── input_agent.py          # Input Understanding Agent
    │   ├── safety_agent.py         # Safety Agent
    │   ├── strategy_agent.py       # Support Strategy Agent
    │   └── response_agent.py       # Response Generator Agent
    ├── core/
    │   ├── __init__.py
    │   ├── groq_client.py          # GROQ API wrapper
    │   ├── memory.py               # Conversation memory
    │   └── orchestrator.py         # Agent orchestration
    ├── safety/
    │   ├── __init__.py
    │   ├── rule_engine.py          # Rule-based safety checks
    │   ├── crisis_detector.py      # Pattern detection
    │   └── resources.py            # Crisis resources
    └── utils/
        ├── __init__.py
        ├── schemas.py              # Pydantic models
        └── helpers.py              # Utility functions
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- GROQ API key

### Installation

1. **Clone the repository**
   ```bash
   cd "Multilingual Agentic AI Mental Health Support Assistant"
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   # Copy example env file
   cp .env.example .env
   
   # Edit .env and add your GROQ API key
   # GROQ_API_KEY=your_api_key_here
   ```

5. **Run the application**
   ```bash
   streamlit run app.py
   ```

6. **Access the application**
   
   Open your browser and navigate to `http://localhost:8501`

---

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GROQ_API_KEY` | Your GROQ API key | Required |
| `DEBUG` | Enable debug mode | `false` |
| `LOG_LEVEL` | Logging level | `INFO` |

### Model Configuration

Models can be configured in `config/settings.py`:

```python
orchestrator_model: str = "llama-3.3-70b-versatile"
primary_model: str = "llama-3.3-70b-versatile"
reasoning_model: str = "qwen/qwen3-32b"
fast_model: str = "llama-3.1-8b-instant"
```

---

## 🔐 Ethical Considerations

### What This System Is
- An emotional support and wellbeing assistant
- A safe space for expression and validation
- A tool for emotional self-awareness
- A bridge to professional support

### What This System Is NOT
- A therapist or counselor
- A diagnostic tool
- A medical advice provider
- A crisis intervention service
- A replacement for professional care

### Design Principles
1. **Safety First**: Err on the side of caution in all safety decisions
2. **Humility**: Clear disclaimers about AI limitations
3. **Empowerment**: Encourage professional support, not dependency
4. **Privacy**: Session-based memory, no persistent storage
5. **Inclusivity**: Multilingual support for broader accessibility

---

## 🧪 Testing

### Manual Testing Scenarios

1. **Basic Support**
   - Greetings and casual conversation
   - Expressing everyday stress
   - Seeking perspective on challenges

2. **Emotional Support**
   - Expressing sadness or anxiety
   - Sharing difficult experiences
   - Venting frustrations

3. **Safety Scenarios** (Test with caution)
   - Expressions of hopelessness
   - Indirect crisis indicators
   - Escalation patterns

4. **Multilingual Testing**
   - Pure Hindi/Telugu/Bengali input
   - Code-switching (Hinglish)
   - Emotional expressions in native language

---

## 📝 License

This project is for educational and research purposes. If deployed in any production context, ensure compliance with local regulations regarding AI in mental health support.


---

## 📬 Support

For questions or issues:
1. Check the troubleshooting section above
2. Review the configuration guide
3. Ensure your GROQ API key is valid and has sufficient quota

---

*Built with care for mental health support accessibility*
