# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

from app.prompts import (
    EVALUATION_AGENT_PROMPT,
    ROLEPLAY_AGENT_PROMPT,
    ROOT_AGENT_PROMPT,
)
from app.tools import end_roleplay


async def initialize_session_state(callback_context: CallbackContext) -> None:
    """Ensures necessary state variables are initialized in the session state."""
    state = callback_context.state
    if "phase" not in state:
        state["phase"] = "roleplay"
    if "scenario" not in state:
        state["scenario"] = "General conversation"
    if "character_description" not in state:
        state["character_description"] = "A friendly colleague"
    if "user_objective" not in state:
        state["user_objective"] = "Have a pleasant conversation"


# We use a helper model definition
model = Gemini(
    model="gemini-2.5-flash",
    retry_options=types.HttpRetryOptions(attempts=3),
)

# 1. Roleplay Agent: stays in character as the simulated person
roleplay_agent = Agent(
    name="roleplay_agent",
    model=model,
    instruction=ROLEPLAY_AGENT_PROMPT,
    tools=[end_roleplay],
    description="Handles the active conversation phase while staying in character.",
)

# 2. Evaluation Agent: reviews conversation history and provides feedback
evaluation_agent = Agent(
    name="evaluation_agent",
    model=model,
    instruction=EVALUATION_AGENT_PROMPT,
    description="Provides communication coaching feedback once the roleplay is finished.",
)

# 3. Root Agent: Orchestrator that routes between the two sub-agents
root_agent = Agent(
    name="root_agent",
    model=model,
    instruction=ROOT_AGENT_PROMPT,
    sub_agents=[roleplay_agent, evaluation_agent],
    before_agent_callback=initialize_session_state,
)

app = App(
    root_agent=root_agent,
    name="app",
)

