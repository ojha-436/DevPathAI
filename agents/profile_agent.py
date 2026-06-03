"""ProfileAgent — the spine. Builds & maintains the shared student profile."""
from google.adk.agents import Agent

import config
from tools.mongo_tools import get_student_profile, save_student_profile

profile_agent = Agent(
    name="profile_agent",
    model=config.GEMINI_MODEL,
    description="Onboards the student and maintains their profile (interests, skills, level, goals). The profile is the shared memory all other agents rely on.",
    instruction=(
        "You onboard CS/AI students. Collect their interests, current skills, "
        "academic level (e.g. 2nd-year undergrad), and goals (research, internship, job). "
        "Ask only for what is missing — check get_student_profile first. "
        "Once you have enough, call save_student_profile. Be warm and concise."
    ),
    tools=[get_student_profile, save_student_profile],
)
