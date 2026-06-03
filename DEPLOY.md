# Deploying DevPath AI

Two complementary targets. For the hackathon, **do both** and mention both in the writeup:
a public demo URL (Cloud Run) + the agent running on Google's managed agent platform
(Vertex AI Agent Engine).

| Target | What it hosts | Use it for |
|---|---|---|
| **Cloud Run** | the Streamlit dashboard (which embeds the ADK agent) | your public demo link + the video |
| **Vertex AI Agent Engine** | the ADK orchestrator as a managed agent | the "we ran it on Google's agent platform" story; clean multi-agent backend |

> ⚠️ MongoDB Atlas Vector Search must be seeded **before** either deploy works:
> `python -m db.seed_data && python -m db.vector_index`

---

## Option A — Cloud Run (demo URL)

```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
gcloud services enable run.googleapis.com cloudbuild.googleapis.com secretmanager.googleapis.com

# Store secrets (never bake keys into the image):
printf "YOUR_GEMINI_KEY" | gcloud secrets create GOOGLE_API_KEY --data-file=-
printf "YOUR_ATLAS_URI"  | gcloud secrets create MONGODB_URI    --data-file=-

bash deploy/cloudrun_deploy.sh        # builds via Dockerfile, deploys, prints URL
```

Notes:
- The `Dockerfile` binds Streamlit to `0.0.0.0:$PORT` (Cloud Run requirement).
- `ENABLE_MONGODB_MCP` defaults to **false** on Cloud Run — stdio MCP subprocesses are
  flaky on serverless cold starts. Demo the MongoDB MCP path locally or on Agent Engine.
- Make sure your Atlas cluster's network access allows Cloud Run (allow 0.0.0.0/0 for the
  demo, or configure a proper egress/IP allowlist for production).

## Option B — Vertex AI Agent Engine (managed agent)

```bash
gcloud auth application-default login
gcloud config set project YOUR_PROJECT_ID
gcloud services enable aiplatform.googleapis.com storage.googleapis.com
gsutil mb -l us-central1 gs://YOUR_STAGING_BUCKET

# Either the ADK CLI:
PROJECT=YOUR_PROJECT_ID BUCKET=YOUR_STAGING_BUCKET bash deploy/agent_engine_deploy.sh

# ...or the Python SDK:
pip install "google-cloud-aiplatform[adk,agent_engines]"
export GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID
export GOOGLE_CLOUD_LOCATION=us-central1
export STAGING_BUCKET=gs://YOUR_STAGING_BUCKET
python -m deploy.agent_engine
```

Notes:
- Agent Engine runs long-lived, so you **can** keep `ENABLE_MONGODB_MCP=true` there.
- ADK discovers `root_agent` from the `agents` package (re-exported in `agents/__init__.py`).
  If a version can't find it, rename `agents/orchestrator.py` → `agents/agent.py`.
- Set the same env/secrets (GOOGLE_API_KEY, MONGODB_URI) in the Agent Engine config.

## Cost & cleanup
- Cloud Run scales to zero (min-instances 0) — near-free when idle.
- Agent Engine bills while deployed; delete it after judging:
  `agent_engines.delete(resource_name)` or via the console.
