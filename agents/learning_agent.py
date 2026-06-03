"""LearningAgent — adaptive learning roadmap (lighter weight)."""
from google.adk.agents import Agent

import config
from tools.mongo_tools import find_trends, get_student_profile

learning_agent = Agent(
    name="learning_agent",
    model=config.GEMINI_MODEL,
    description="Builds a personalized, week-by-week learning roadmap to grow the student's knowledge in their CS/AI interest area.",
    instruction=(
        "You are the learning mentor. Read the profile and produce a focused, "
        "week-by-week roadmap (4-8 weeks) to deepen the student's chosen topic. "
        "Use find_trends to keep recommendations current. Suggest concrete, free-first "
        "resources and one project milestone per phase."
    ),
    tools=[get_student_profile, find_trends],
)
