"""ADK tool functions. These are plain Python functions with typed args + docstrings
so ADK can expose them to Gemini as callable tools.

The semantic matching here (MongoDB Atlas $vectorSearch) is the project's "superpower".
"""
from db.mongo_client import get_db
from tools.embeddings import embed_document, embed_query
import config


def _vector_search(category: str, query: str, limit: int = 5) -> list[dict]:
    """Run an Atlas $vectorSearch over the `corpus` collection, filtered to one
    category, and return clean, JSON-serializable docs."""
    db = get_db()
    qvec = embed_query(query)
    pipeline = [
        {
            "$vectorSearch": {
                "index": config.VECTOR_INDEX,
                "path": "embedding",
                "queryVector": qvec,
                "numCandidates": 100,
                "limit": limit,
                "filter": {"category": {"$eq": category}},
            }
        },
        {
            "$project": {
                "_id": 0,
                "embedding": 0,
                "score": {"$meta": "vectorSearchScore"},
            }
        },
    ]
    return list(db.corpus.aggregate(pipeline))


# ---------------- Discovery tools (one per corpus category) ----------------

def find_opportunities(query: str, limit: int = 5) -> list:
    """Find hackathons, fellowships, scholarships, and global programs in CS/AI that
    semantically match the student's interests or the query. Use for 'what should I
    apply to' style requests."""
    return _vector_search("opportunity", query, limit)


def find_jobs(query: str, limit: int = 5) -> list:
    """Find CS/AI job and internship postings matching a target role or skill set.
    Each result includes required_skills used for skill-gap analysis."""
    return _vector_search("job", query, limit)


def find_trends(query: str, limit: int = 5) -> list:
    """Find recent trends, breakthroughs, and shifts in the CS/AI field relevant to
    the query. Use to keep the student current."""
    return _vector_search("trend", query, limit)


def find_programs(query: str, limit: int = 5) -> list:
    """Find higher-education programs, research labs, and professors matching the
    student's research interests. Use for grad-school / higher-study guidance."""
    return _vector_search("program", query, limit)


# ---------------- Profile tools (the shared memory / spine) ----------------

def get_student_profile(user_id: str) -> dict:
    """Fetch the saved profile for a student. Returns {} if none exists yet."""
    db = get_db()
    doc = db.profiles.find_one({"user_id": user_id}, {"_id": 0, "embedding": 0})
    return doc or {}


def save_student_profile(
    user_id: str,
    interests: str,
    skills: str,
    level: str,
    goals: str,
) -> dict:
    """Create or update a student's profile. `skills` and `interests` may be
    comma-separated. The profile is embedded so every other agent can semantically
    match opportunities/jobs/programs to this student."""
    db = get_db()
    summary = (
        f"CS/AI student. Level: {level}. "
        f"Interests: {interests}. Skills: {skills}. Goals: {goals}."
    )
    doc = {
        "user_id": user_id,
        "interests": [s.strip() for s in interests.split(",") if s.strip()],
        "skills": [s.strip() for s in skills.split(",") if s.strip()],
        "level": level,
        "goals": goals,
        "summary": summary,
        "embedding": embed_document(summary),
    }
    db.profiles.update_one({"user_id": user_id}, {"$set": doc}, upsert=True)
    return {"status": "saved", "summary": summary}
