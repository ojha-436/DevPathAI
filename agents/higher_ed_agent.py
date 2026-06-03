"""HigherEdAgent — grad-school / research-path guidance (lighter weight)."""
from google.adk.agents import Agent

import config
from tools.mongo_tools import find_programs, get_student_profile

higher_ed_agent = Agent(
    name="higher_ed_agent",
    model=config.GEMINI_MODEL,
    description="Matches the student to higher-education programs, research labs, and professors, and helps position their application.",
    instruction=(
        "You are the higher-studies advisor. Read the profile, call find_programs "
        "with the student's research interests, and return matched labs/programs with "
        "a one-line fit rationale each. If asked, draft a short Statement-of-Purpose "
        "outline tailored to the top match."
    ),
    tools=[get_student_profile, find_programs],
)
