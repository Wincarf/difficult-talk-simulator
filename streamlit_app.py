import asyncio
import os
from dotenv import load_dotenv
load_dotenv(override=True)
import streamlit as st
import nest_asyncio

# Apply nest_asyncio to support nested event loops in Streamlit
nest_asyncio.apply()

from google.adk.runners import Runner
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.genai import types

from app.agent import app as adk_app
from app.tools import PRESET_SCENARIOS

# Set page configuration with a custom title and icon
st.set_page_config(
    page_title="Difficult Conversations Simulator",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Premium styling custom CSS
st.markdown(
    """
    <style>
    /* Gradient headers */
    .main-title {
        font-size: 3rem;
        font-weight: 800;
        background: linear-gradient(90deg, #ff4b4b, #ff7676, #4b89ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .subtitle {
        color: #7f8c8d;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
    /* Scenario cards styling */
    .preset-card {
        padding: 1.5rem;
        border-radius: 10px;
        background-color: #f8f9fa;
        border-left: 5px solid #ff4b4b;
        margin-bottom: 1rem;
    }
    .dark .preset-card {
        background-color: #1e1e1e;
        border-left: 5px solid #ff4b4b;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ──────────────────────────────────────────────────────────────────────────────
# Initialization of session state
# ──────────────────────────────────────────────────────────────────────────────

if "session_service" not in st.session_state:
    st.session_state.session_service = InMemorySessionService()



if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "session_active" not in st.session_state:
    st.session_state.session_active = False

if "phase" not in st.session_state:
    st.session_state.phase = "setup"  # "setup", "roleplay", "evaluation"

USER_ID = "streamlit-user"
SESSION_ID = "active-simulator-session"


# ──────────────────────────────────────────────────────────────────────────────
# Helper Functions
# ──────────────────────────────────────────────────────────────────────────────


def clear_model_cache():
    """Clears cached Gemini model clients so they recreate under the active event loop."""
    from app.agent import model as adk_model, roleplay_agent, evaluation_agent, root_agent
    for m in (adk_model, roleplay_agent.model, evaluation_agent.model, root_agent.model):
        if m:
            for key in ('api_client', '_api_backend', '_live_api_client'):
                if key in m.__dict__:
                    try:
                        delattr(m, key)
                    except AttributeError:
                        pass


async def get_or_create_session_with_state(
    scenario: str, char_desc: str, objective: str
):
    """Initializes or resets the session state with simulator parameters."""
    clear_model_cache()
    service = st.session_state.session_service
    # Delete old session if it exists to start fresh
    try:
        await service.delete_session(
            app_name=adk_app.name, user_id=USER_ID, session_id=SESSION_ID
        )
    except Exception:
        pass

    session = await service.create_session(
        app_name=adk_app.name,
        user_id=USER_ID,
        session_id=SESSION_ID,
        state={
            "phase": "roleplay",
            "scenario": scenario,
            "character_description": char_desc,
            "user_objective": objective,
        }
    )
    return session


async def run_agent_turn(user_text: str = None) -> str:
    """Runs a single agent turn asynchronously and retrieves the response."""
    clear_model_cache()
    runner = Runner(
        app=adk_app,
        session_service=st.session_state.session_service,
        auto_create_session=True,
    )
    new_message = None
    if user_text:
        new_message = types.Content(
            role="user", parts=[types.Part.from_text(text=user_text)]
        )

    response_text = ""
    async for event in runner.run_async(
        user_id=USER_ID, session_id=SESSION_ID, new_message=new_message
    ):
        if event.is_final_response() and event.content and event.content.parts:
            response_text = event.content.parts[0].text

    # Re-sync current phase from session state
    session = await st.session_state.session_service.get_session(
        app_name=adk_app.name, user_id=USER_ID, session_id=SESSION_ID
    )
    if session and "phase" in session.state:
        st.session_state.phase = session.state["phase"]

    return response_text


def start_roleplay(scenario: str, char_desc: str, objective: str):
    """Synchronous wrapper to begin roleplay."""
    clear_model_cache()
    asyncio.run(
        get_or_create_session_with_state(scenario, char_desc, objective)
    )
    st.session_state.chat_history = []
    st.session_state.session_active = True
    st.session_state.phase = "roleplay"

    # Trigger the first character turn
    first_response = asyncio.run(
        run_agent_turn("[System: Begin the roleplay scenario. Deliver your opening line.]")
    )
    if first_response:
        st.session_state.chat_history.append(
            {"role": "assistant", "content": first_response}
        )


def trigger_evaluation():
    """Manually switches phase to evaluation and requests feedback."""
    clear_model_cache()
    service = st.session_state.session_service
    # Mutate the session state directly in memory storage
    if (
        adk_app.name in service.sessions
        and USER_ID in service.sessions[adk_app.name]
        and SESSION_ID in service.sessions[adk_app.name][USER_ID]
    ):
        service.sessions[adk_app.name][USER_ID][SESSION_ID].state["phase"] = "evaluation"

    st.session_state.phase = "evaluation"
    eval_response = asyncio.run(
        run_agent_turn("Evaluate the conversation and provide structured feedback.")
    )
    if eval_response:
        st.session_state.chat_history.append(
            {"role": "evaluator", "content": eval_response}
        )


# ──────────────────────────────────────────────────────────────────────────────
# Sidebar: Setup and Controls
# ──────────────────────────────────────────────────────────────────────────────

with st.sidebar:
    st.image(
        "https://images.unsplash.com/photo-1573497019940-1c28c88b4f3e?auto=format&fit=crop&q=80&w=300",
        caption="Practice conversations in a safe space.",
        use_container_width=True,
    )

    st.title("Scenario Setup")

    # Select preset or custom
    preset_labels = [p["label"] for p in PRESET_SCENARIOS]
    selected_label = st.selectbox("Choose a Scenario", preset_labels)
    selected_preset = next(
        p for p in PRESET_SCENARIOS if p["label"] == selected_label
    )

    # Scenarios Fields
    if selected_label == "Custom scenario":
        scenario = st.text_input(
            "Scenario Name", placeholder="e.g. Asking for a remote work exception"
        )
        char_desc = st.text_area(
            "Character Description",
            placeholder="e.g. An old-school manager who values face-to-face team work...",
        )
        objective = st.text_input(
            "Your Objective",
            placeholder="e.g. Agree on a hybrid schedule (3 days remote)",
        )
    else:
        scenario = st.text_input("Scenario Name", value=selected_preset["scenario"])
        char_desc = st.text_area(
            "Character Description", value=selected_preset["character_description"]
        )
        objective = st.text_input(
            "Your Objective", value=selected_preset["default_objective"]
        )

    st.divider()

    # Start and End buttons
    if st.button(
        "🚀 Start/Restart Roleplay",
        use_container_width=True,
        type="primary",
        disabled=(not scenario or not char_desc or not objective),
    ):
        start_roleplay(scenario, char_desc, objective)
        st.rerun()

    if st.session_state.session_active and st.session_state.phase == "roleplay":
        if st.button(
            "📈 Finish & Get Feedback", use_container_width=True, type="secondary"
        ):
            trigger_evaluation()
            st.rerun()


# ──────────────────────────────────────────────────────────────────────────────
# Main Chat Area
# ──────────────────────────────────────────────────────────────────────────────

st.markdown('<div class="main-title">Difficult Conversations Simulator</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">An AI-powered roleplay simulator to build confidence and communication skills</div>', unsafe_allow_html=True)

if not st.session_state.session_active:
    # Onboarding instructions
    st.info(
        "👋 Welcome! To begin, select a preset scenario in the sidebar on the left, "
        "review or customize the character profile and your objective, and click **Start Roleplay**."
    )

    st.markdown("### How it works:")
    cols = st.columns(3)
    with cols[0]:
        st.markdown("#### 1. Set the Stage")
        st.write(
            "Choose a template or customize a scenario from scratch to match a real-life situation."
        )
    with cols[1]:
        st.markdown("#### 2. Stay in Character")
        st.write(
            "Engage with the persona. The AI will challenge you and respond as they would."
        )
    with cols[2]:
        st.markdown("#### 3. Empathy Coaching")
        st.write(
            "When finished, get structured feedback on your tone, structure, and alternative phrasing."
        )

else:
    # Show current scenario parameters
    st.caption(f"**Current Scenario:** {scenario}")
    st.caption(f"**Your Objective:** {objective}")

    # Render previous messages
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            with st.chat_message("user"):
                st.write(msg["content"])
        elif msg["role"] == "assistant":
            with st.chat_message("assistant", avatar="🧑‍💼"):
                st.write(msg["content"])
        elif msg["role"] == "evaluator":
            with st.chat_message("assistant", avatar="🎓"):
                st.info(msg["content"])

    # Chat Input handles turns
    if st.session_state.phase == "roleplay":
        user_input = st.chat_input("Say something to continue the roleplay...")
        if user_input:
            # 1. Append user message to chat history
            st.session_state.chat_history.append(
                {"role": "user", "content": user_input}
            )

            # 2. Re-render UI to show user's last message immediately
            st.rerun()

    # Trigger turn if user last sent a message but assistant hasn't responded yet
    if (
        st.session_state.chat_history
        and st.session_state.chat_history[-1]["role"] == "user"
    ):
        last_user_message = st.session_state.chat_history[-1]["content"]
        with st.spinner("Simulating response..."):
            response = asyncio.run(run_agent_turn(last_user_message))

        if response:
            # If the tool ends the session, the phase transitions to evaluation.
            if st.session_state.phase == "evaluation":
                # Automatically request coaching report
                st.session_state.chat_history.append(
                    {"role": "assistant", "content": response}
                )
                with st.spinner("Reviewing conversation and preparing coaching report..."):
                    eval_response = asyncio.run(
                        run_agent_turn("Evaluate the conversation and provide structured feedback.")
                    )
                if eval_response:
                    st.session_state.chat_history.append(
                        {"role": "evaluator", "content": eval_response}
                    )
            else:
                st.session_state.chat_history.append(
                    {"role": "assistant", "content": response}
                )
        st.rerun()

    if st.session_state.phase == "evaluation":
        st.success(
            "🎉 Practice session completed! Review your personalized coaching feedback below."
        )
