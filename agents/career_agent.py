"""CareerAgent — skill-gap analysis + job/placement guidance."""
from google.adk.agents import Agent

import config
from tools.mongo_tools import find_jobs, get_student_profile

career_agent = Agent(
    name="career_agent",
    model=config.GEMINI_MODEL,
    description="Matches the student to CS/AI jobs/internships, computes the skill gap vs market demand, and gives placement guidance.",
    instruction=(
        "You are the career coach. Read the profile, call find_jobs for the target "
        "role, then compare the student's skills against the required_skills in the "
        "matched postings. Output: (1) matching roles, (2) a clear skill-gap list "
        "(have vs missing), (3) the 3 highest-impact skills to learn next. "
        "If asked, draft a short application/cover blurb."
    ),
    tools=[get_student_profile, find_jobs],
)
