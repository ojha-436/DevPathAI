"""UI-facing data access: rich user profile + persistent chat history.

Kept separate from tools/mongo_tools.py (the ADK agent tools) so the dashboard can
store richer profile fields and chat transcripts without changing the agent's tool API.
"""
from datetime import datetime, timezone

from db.mongo_client import get_db
from tools.embeddings import embed_document


# ---------------- Profile ----------------

def get_user_profile(user_id: str) -> dict:
    db = get_db()
    return db.profiles.find_one({"user_id": user_id}, {"_id": 0, "embedding": 0}) or {}


def upsert_user_profile(
    user_id: str,
    name: str,
    email: str,
    college: str,
    degree: str,
    year: str,
    field: str,
    interests: str,
    skills: str,
    goals: str,
) -> dict:
    """Save the full student profile and (re)compute its embedding so all agents
    keep matching opportunities/jobs/programs to this student semantically."""
    db = get_db()
    summary = (
        f"{name}, CS/AI student at {college}. {degree}, year {year}. "
        f"Field of interest: {field}. Interests: {interests}. Skills: {skills}. "
        f"Goals: {goals}."
    )
    doc = {
        "user_id": user_id,
        "name": name,
        "email": email,
        "college": college,
        "degree": degree,
        "year": year,
        "field": field,
        "interests": [s.strip() for s in interests.split(",") if s.strip()],
        "skills": [s.strip() for s in skills.split(",") if s.strip()],
        "goals": goals,
        "level": f"{degree} (year {year})".strip(),
        "summary": summary,
        "embedding": embed_document(summary),
    }
    db.profiles.update_one({"user_id": user_id}, {"$set": doc}, upsert=True)
    return doc


# ---------------- Chat history ----------------

def save_message(user_id: str, role: str, text: str) -> None:
    get_db().chat_history.insert_one(
        {"user_id": user_id, "role": role, "text": text, "ts": datetime.now(timezone.utc)}
    )


def load_history(user_id: str, limit: int = 200) -> list:
    db = get_db()
    return list(
        db.chat_history.find({"user_id": user_id}, {"_id": 0, "embedding": 0})
        .sort("ts", 1)
        .limit(limit)
    )


def clear_history(user_id: str) -> None:
    get_db().chat_history.delete_many({"user_id": user_id})
