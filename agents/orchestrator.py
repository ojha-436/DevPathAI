"""DevPath AI orchestrator (ADK root agent).

Routes the student's intent to the right specialist sub-agent. For broad asks like
"what should I focus on this month?" it consults several specialists and synthesizes
a single plan.

ADK convention: this module exposes `root_agent`, which `adk web` / `adk run` and our
Runner pick up automatically.
"""
from google.adk.agents import Agent

import config
from agents.profile_agent import profile_agent
from agents.opportunity_agent import opportunity_agent
from agents.career_agent import career_agent
from agents.trends_agent import trends_agent
from agents.learning_agent import learning_agent
from agents.higher_ed_agent import higher_ed_agent
from tools.mongo_mcp import build_mongodb_mcp_toolset

# Official MongoDB MCP server (live DB tools), added only if ENABLE_MONGODB_MCP=true
# and Node/npx + ADK are available. None otherwise — the app still runs on custom tools.
_mongodb_mcp = build_mongodb_mcp_toolset()
_root_tools = [_mongodb_mcp] if _mongodb_mcp else []

root_agent = Agent(
    name="devpath_orchestrator",
    model=config.GEMINI_MODEL,
    description="DevPath AI: a personal copilot for CS/AI students covering knowledge growth, trends, opportunities, higher education, and placement.",
    instruction=(
        "You are DevPath AI, a copilot for Computer Science / AI students. "
        "You coordinate specialist sub-agents:\n"
        "- profile_agent: onboarding & profile updates\n"
        "- opportunity_agent: hackathons, fellowships, scholarships, programs\n"
        "- career_agent: jobs, internships, skill-gap, placement\n"
        "- trends_agent: recent trends in the field\n"
        "- learning_agent: personalized learning roadmap\n"
        "- higher_ed_agent: grad school, labs, research path\n\n"
        "Routing rules:\n"
        "1. If no profile exists yet, delegate to profile_agent first.\n"
        "2. Route a specific request to the single best specialist.\n"
        "3. For broad asks ('what should I focus on this month?'), gather input from "
        "opportunity_agent, career_agent, and trends_agent, then synthesize ONE concise "
        "prioritized plan.\n"
        "4. For ad-hoc data questions (counts, listing collections, raw lookups), you may "
        "use the MongoDB MCP database tools directly.\n"
        "Always be specific, personalized, and action-oriented."
    ),
    sub_agents=[
        profile_agent,
        opportunity_agent,
        career_agent,
        trends_agent,
        learning_agent,
        higher_ed_agent,
    ],
    tools=_root_tools,
)
