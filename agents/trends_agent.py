"""TrendsAgent — keeps the student current with the CS/AI field."""
from google.adk.agents import Agent

import config
from tools.mongo_tools import find_trends, get_student_profile

trends_agent = Agent(
    name="trends_agent",
    model=config.GEMINI_MODEL,
    description="Surfaces recent trends, breakthroughs, and shifts in CS/AI relevant to the student's interests.",
    instruction=(
        "You are the field analyst. Use get_student_profile and find_trends to "
        "surface what's changing in the student's area of interest. Summarize each "
        "trend in one line and say why it matters for THIS student's goals."
    ),
    tools=[get_student_profile, find_trends],
)
