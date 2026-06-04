"""Deploy the DevPath orchestrator to Vertex AI Agent Engine via the Python SDK.

Alternative to deploy/agent_engine_deploy.sh (use whichever your ADK version supports).

Prereqs:
    pip install "google-cloud-aiplatform[adk,agent_engines]"
    gcloud auth application-default login
    set env: GOOGLE_CLOUD_PROJECT, GOOGLE_CLOUD_LOCATION, STAGING_BUCKET (gs://...)

Run:  python -m deploy.agent_engine
"""
import os

import vertexai
from vertexai import agent_engines
from vertexai.preview import reasoning_engines

import config
from agents.orchestrator import root_agent

PROJECT = os.environ["GOOGLE_CLOUD_PROJECT"]
LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
STAGING_BUCKET = os.environ["STAGING_BUCKET"]  # e.g. gs://my-bucket


def main():
    vertexai.init(project=PROJECT, location=LOCATION, staging_bucket=STAGING_BUCKET)

    # Wrap the ADK agent so Agent Engine can serve it.
    app = reasoning_engines.AdkApp(agent=root_agent, enable_tracing=True)

    remote = agent_engines.create(
        agent_engine=app,
        display_name="DevPath AI",
        requirements=[
            # MUST include aiplatform[agent_engines] — the container unpickles an
            # AdkApp (from vertexai), so vertexai must be importable at runtime.
            "google-cloud-aiplatform[adk,agent_engines]>=1.155.0",
            "google-adk>=0.3.0",
            "google-genai>=0.3.0",
            "pymongo>=4.8",
            "python-dotenv>=1.0",
        ],
        # ship our own packages (agents/, tools/, db/, config.py) with the deployment
        extra_packages=["agents", "tools", "db", "config.py"],
        # the deployed agent needs the same config the local app has
        env_vars={
            # IMPORTANT: do NOT set GOOGLE_API_KEY here — its presence makes the managed
            # session service use the key's project (which lacks the platform API) and
            # fail with 403. Instead pass the key as GEMINI_EMBED_KEY, read ONLY by
            # tools/embeddings.py. The agent model + sessions then run on Vertex AI in
            # this project (GOOGLE_CLOUD_PROJECT/LOCATION/USE_VERTEXAI are auto-set & reserved).
            "GEMINI_EMBED_KEY": config.GOOGLE_API_KEY,
            "MONGODB_URI": config.MONGODB_URI,
            # Agent Engine runs on Vertex AI in us-central1, where the Gemini 3 *preview*
            # models are not yet published (they're on Vertex `global` / AI Studio only).
            # So pin a Vertex-us-central1-available model here. The Cloud Run dashboard
            # uses Gemini 3 via AI Studio (config.GEMINI_MODEL).
            "GEMINI_MODEL": "gemini-2.5-flash",
            "EMBEDDING_MODEL": config.EMBEDDING_MODEL,
            "EMBEDDING_DIMS": str(config.EMBEDDING_DIMS),
            "DB_NAME": config.DB_NAME,
            "VECTOR_INDEX": config.VECTOR_INDEX,
            "DEFAULT_USER": config.DEFAULT_USER,
            "ENABLE_MONGODB_MCP": "false",
        },
    )
    print("Deployed Agent Engine resource:", remote.resource_name)


if __name__ == "__main__":
    main()
