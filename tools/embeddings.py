"""Gemini embeddings helper. Used both for seeding the corpus and for queries."""
from google import genai
from google.genai import types

import config

_client = None


def _get_client():
    """Lazily create the Gemini client so importing the agents doesn't require a key."""
    global _client
    if _client is None:
        # Force the Gemini Developer API (AI Studio) for embeddings via the API key,
        # regardless of any GOOGLE_GENAI_USE_VERTEXAI env (the agent itself may run in
        # Vertex mode on Agent Engine, but embeddings stay on the API key).
        _client = genai.Client(api_key=config.EMBED_API_KEY, vertexai=False)
    return _client


def _embed(text: str, task_type: str) -> list[float]:
    text = (text or "").strip() or " "
    resp = _get_client().models.embed_content(
        model=config.EMBEDDING_MODEL,
        contents=text,
        config=types.EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=config.EMBEDDING_DIMS,
        ),
    )
    return list(resp.embeddings[0].values)


def embed_document(text: str) -> list[float]:
    """Embed a corpus record (opportunity, job, trend, program, profile)."""
    return _embed(text, "RETRIEVAL_DOCUMENT")


def embed_query(text: str) -> list[float]:
    """Embed a search query. Different task_type improves retrieval quality."""
    return _embed(text, "RETRIEVAL_QUERY")
