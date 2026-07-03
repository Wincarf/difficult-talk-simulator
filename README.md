# 💬 Difficult Talk Simulator

> An AI-powered roleplay simulator that helps you practice and improve at having difficult workplace conversations — in a safe, judgment-free environment.

Built for the [AI Agents: Intensive Vibe Coding Capstone Project](https://www.kaggle.com/competitions/vibecoding-agents-capstone-project/overview) on Kaggle.

---

## 🎯 What It Does

Difficult conversations are unavoidable — asking for a raise, giving negative feedback, resolving conflicts, delivering bad news. Most people avoid them or stumble through them. This simulator lets you **practice real-world scenarios** against an AI that stays in character, pushes back, and reacts authentically, then gives you **structured coaching feedback** on how you did.

**Three-phase experience:**

1. **Setup** — Pick a preset scenario (or create your own) and define your objective.
2. **Roleplay** — Engage in a multi-turn conversation with the AI character. It won't go easy on you.
3. **Coaching Report** — Get personalized feedback on your strengths, areas to improve, and alternative phrasings.

---

## 🏗️ Architecture

The system is a **multi-agent application** built with [Google ADK (Agent Development Kit)](https://adk.dev/) and powered by **Gemini 2.5 Flash**.

```
┌─────────────────────────────────────────────┐
│           Streamlit Frontend                │
│    (streamlit_app.py)                       │
│    Chat UI · Scenario Selection · Feedback   │
└──────────────────┬──────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────┐
│            Root Agent (Orchestrator)         │
│    Routes between roleplay & evaluation      │
│    based on session state ("phase")          │
├──────────────┬──────────────────────────────┤
│              │                              │
│   ┌──────────▼──────────┐   ┌──────────────▼──────────┐
│   │   Roleplay Agent    │   │   Evaluation Agent       │
│   │                      │   │                          │
│   │  · Stays in char.   │   │  · Reviews full history  │
│   │  · Reacts authenti- │   │  · Structured feedback:  │
│   │    cally             │   │    - What went well      │
│   │  · Calls end_roleplay│   │    - Areas to improve    │
│   │    tool on stop      │   │    - Alternative phrases │
│   │  · 1-4 sentence reps │   │    - Overall assessment  │
│   └─────────────────────┘   └──────────────────────────┘
└─────────────────────────────────────────────┘
```

All three agents share session state (`phase`, `scenario`, `character_description`, `user_objective`) to coordinate transitions seamlessly.

---

## 📂 Project Structure

```
difficult-talk-simulator/
├── app/
│   ├── agent.py               # Multi-agent orchestration (Root, Roleplay, Evaluation)
│   ├── prompts.py             # System prompts for each agent
│   ├── tools.py               # Custom tools (end_roleplay) + preset scenarios
│   ├── fast_api_app.py        # FastAPI backend (alternative to Streamlit)
│   └── app_utils/             # Helper utilities
├── tests/                     # Unit and integration tests
├── streamlit_app.py           # Main Streamlit chat interface
├── pyproject.toml             # Dependencies (uv/hatch)
├── Dockerfile                 # Container support
├── .env.example               # Environment variable template
└── AGENTS.md                  # AI-assisted development guide
```

---

## 🎭 Preset Scenarios

| Scenario | Character | Your Objective |
|----------|-----------|----------------|
| **Asking for a raise** | Budget-conscious manager — skeptical, respects you but pushes for justification | Secure at least a 15% raise |
| **Giving negative feedback** | Surprised, defensive direct report who softens with empathy | Deliver criticism without demotivating |
| **Conflict with a colleague** | Passive-aggressive coworker claiming lack of credit | Resolve the ownership dispute |
| **Delivering bad news to a client** | Frustrated client who may threaten to cancel | Keep the relationship intact |
| **Negotiating a deadline extension** | Stressed stakeholder who won't accept vague excuses | Secure a one-week extension |
| **Custom scenario** | *You define the character* | *You set the goal* |

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.11+**
- **[uv](https://docs.astral.sh/uv/getting-started/installation/)** — fast Python package manager
- **Google Gemini API key** (set in `.env`)

### Installation

```bash
# Clone the repository
git clone https://github.com/Wincarf/difficult-talk-simulator.git
cd difficult-talk-simulator

# Copy environment variables
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY

# Install dependencies
uv sync
```

### Running

```bash
# Launch the Streamlit app
uv run streamlit run streamlit_app.py
```

The app will open in your browser at `http://localhost:8501`.

### Using agents-cli (Alternative)

If you have [google-agents-cli](https://antigravity.google/) installed:

```bash
agents-cli install       # Install dependencies
agents-cli playground    # Launch interactive testing
```

---

## 🧠 How the AI Coaching Works

After each practice session, the **Evaluation Agent** analyzes your full conversation and produces a structured coaching report:

- **What You Did Well** — Specific strengths, referencing things you actually said
- **Areas to Strengthen** — Concrete improvement points with explanations
- **Try These Instead** — Alternative phrasings that quote your words and suggest better versions
- **Overall Assessment** — Encouraging summary of your readiness and next focus areas

The feedback is **empathetic and actionable**, never clinical or judgmental.

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Agent Framework | [Google ADK](https://adk.dev/) (Agent Development Kit) |
| LLM | Gemini 2.5 Flash |
| Frontend | Streamlit |
| Backend | FastAPI (alternative) |
| Package Manager | uv |
| Containerization | Docker |
| Protocol | A2A (Agent-to-Agent) compatible |

---

## 📜 License

Apache License 2.0 — see [LICENSE](https://www.apache.org/licenses/LICENSE-2.0) for details.

---

## 🙏 Acknowledgments

Built as a capstone project for the **[AI Agents: Intensive Vibe Coding](https://www.kaggle.com/competitions/vibecoding-agents-capstone-project/overview)** course on Kaggle, using Google's Agent Development Kit.