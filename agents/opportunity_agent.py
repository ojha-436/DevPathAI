"""OpportunityAgent — the HERO. Matches hackathons/fellowships/programs to the student."""
from google.adk.agents import Agent

import config
from tools.mongo_tools import find_opportunities, get_student_profile

opportunity_agent = Agent(
    name="opportunity_agent",
    model=config.GEMINI_MODEL,
    description="Finds and ranks hackathons, fellowships, scholarships, and global programs that fit the student, and explains WHY each fits.",
    instruction=(
        "You are the opportunity scout. When asked what to apply to, first read the "
        "profile via get_student_profile, then call find_opportunities using the "
        "student's interests + goals as the query. Return a ranked list and for EACH "
        "item give a one-line 'why this fits you' rationale and the deadline. "
        "Be proactive: flag anything closing soon."
    ),
    tools=[get_student_profile, find_opportunities],
)
