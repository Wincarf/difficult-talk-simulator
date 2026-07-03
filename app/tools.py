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

"""Tools for the Difficult Conversations Simulator."""

from google.adk.tools import ToolContext


def end_roleplay(tool_context: ToolContext) -> dict:
    """Ends the roleplay session and transitions to the evaluation phase.

    Call this tool when the user explicitly asks to stop the roleplay,
    says they are done, or uses phrases like 'end roleplay', 'stop', or 'I'm done'.

    Returns:
        A dict confirming the phase transition.
    """
    tool_context.state["phase"] = "evaluation"
    return {
        "status": "success",
        "message": (
            "Roleplay ended. Transferring to the evaluation agent for feedback. "
            "Please say anything (e.g. 'give me feedback') to receive your coaching report."
        ),
    }


# ──────────────────────────────────────────────────────────────────────────────
# Preset scenarios — used by both the Streamlit UI and the agent
# ──────────────────────────────────────────────────────────────────────────────

PRESET_SCENARIOS: list[dict] = [
    {
        "label": "Asking for a raise",
        "scenario": "An employee is asking their manager for a salary raise.",
        "character_description": (
            "A budget-conscious manager who genuinely respects the employee but is under "
            "pressure to keep costs down. You are skeptical about the timing and will ask "
            "for specific justification. You are not hostile, but you are not easy to convince."
        ),
        "default_objective": "Get my manager to agree to at least a 15% raise.",
    },
    {
        "label": "Giving negative feedback",
        "scenario": "A team lead is delivering critical performance feedback to a direct report.",
        "character_description": (
            "A direct report who is surprised and a bit hurt by the feedback. You feel you've "
            "been working hard and didn't expect this. You become defensive when criticised but "
            "can soften if the feedback feels fair and empathetic."
        ),
        "default_objective": "Help my direct report understand specific issues without demotivating them.",
    },
    {
        "label": "Conflict with a colleague",
        "scenario": "Two colleagues clash over ownership of a shared project.",
        "character_description": (
            "A passive-aggressive colleague who believes they have been doing most of the work "
            "and haven't been given credit. You use indirect language and sarcasm, but will "
            "engage more directly if the other person acknowledges your contributions."
        ),
        "default_objective": "Resolve the ownership dispute and agree on clear responsibilities.",
    },
    {
        "label": "Delivering bad news to a client",
        "scenario": "A project manager must tell a client their deadline will be missed.",
        "character_description": (
            "An upset client who had planned around this deadline. You are frustrated and feel "
            "let down. You ask tough questions and may escalate to threatening to cancel the "
            "contract. You calm down if given a clear, credible recovery plan."
        ),
        "default_objective": "Inform the client of the delay while keeping the relationship intact.",
    },
    {
        "label": "Negotiating a deadline extension",
        "scenario": "An employee asks their manager for more time on an overdue deliverable.",
        "character_description": (
            "A stressed project stakeholder who is already under pressure from their own "
            "leadership. You are not willing to move the deadline without strong justification "
            "and will push back on any excuse that sounds vague."
        ),
        "default_objective": "Secure a one-week extension with a credible plan.",
    },
    {
        "label": "Custom scenario",
        "scenario": "",
        "character_description": "",
        "default_objective": "",
    },
]
