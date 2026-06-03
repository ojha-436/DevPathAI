# Project: DevPath AI (Google Cloud Rapid Agent Hackathon)

## What this is
Solo, ~10-day hackathon build. An AI copilot for **CS/AI students**: knowledge growth,
field trends, opportunity discovery (hackathons/fellowships/programs), higher-education
guidance, and job/placement help — all in ONE agent.

## Required stack (judging hinges on deep use of these)
- **Gemini** = brain (set `GEMINI_MODEL` to Gemini 3 id when available)
- **Google ADK** = multi-agent orchestration (orchestrator + 6 specialists)
- **MongoDB Atlas Vector Search** = the "superpower" (partner MCP). Must be Atlas, not local.
- All-Python stack (ADK + Streamlit). Solo balanced builder.

## Key decisions
- Track: OPEN (any domain allowed) — confirmed by user.
- Scope: user wants ALL capabilities in one agent. Feasible because the platform
  (profile spine + orchestrator + vector tool) is built ONCE; each sub-agent is a thin
  prompt + shared tools. Adding a capability ≈ an afternoon.
- HERO feature = opportunity_agent (most demoable). Spine = profile_agent.
- **Hard cut line if behind:** ship profile + opportunity + career + dashboard fully
  working; keep trends/learning/higher_ed light. NEVER sacrifice the 3-min demo video.

## Winning narrative
"One profile, many superpowers, unified by semantic memory." Show the ADK multi-agent
graph + a live `$vectorSearch`. Make it agentic (proactive recommendations), not a chatbot.

## MongoDB used TWO ways (say this in the writeup)
1. **As an MCP server** — official `mongodb-mcp-server` attached to the orchestrator via
   ADK `MCPToolset` (`tools/mongo_mcp.py`, enable with `ENABLE_MONGODB_MCP=true`).
2. **As semantic memory** — Atlas Vector Search (`tools/mongo_tools.py`) for personalized matching.

## Environment (local machine — already set up)
- macOS arm64. System Python is 3.9 (too old: breaks MCP + gcloud). DO NOT use it.
- Python 3.12.13 installed via uv at:
  `$HOME/.local/share/uv/python/cpython-3.12-macos-aarch64-none/bin/python3.12`
- Project venv `.venv` is built on 3.12 with all deps + `mcp`. Use `.venv/bin/python`.
- gcloud SDK 570.0.0 at `$HOME/google-cloud-sdk/bin/gcloud`. Needs CLOUDSDK_PYTHON=3.12
  (exported in `~/.zshrc`). `uv` at `$HOME/.local/bin/uv`.
- Blocked on user credentials: GCP project+billing, `gcloud auth login`, Gemini key, Atlas URI.

## LIVE DEPLOYMENT
- Cloud Run (Streamlit dashboard): https://devpath-ai-840999400117.us-central1.run.app
- Project: gen-lang-client-0882613061 (billing: "Google developer prince" 018DA3)
- Region: us-central1. Models: gemini-2.5-flash + gemini-embedding-001 (768d).
- Atlas: cluster0.mmovrro.mongodb.net, db `devpath`, single `corpus` collection (128 docs)
  + `vector_index` (vector + category filter) to fit M0's 3-index cap.
- Secrets in Secret Manager: GOOGLE_API_KEY, MONGODB_URI (runtime SA has accessor).
- Agent Engine (WORKING): projects/840999400117/locations/us-central1/reasoningEngines/4572977161815719936
  Smoke-tested: session create + multi-agent routing + $vectorSearch all return correctly.
  Deploy gotchas (all solved): (1) requirements MUST include
  `google-cloud-aiplatform[adk,agent_engines]` (container unpickles a vertexai AdkApp);
  (2) GOOGLE_CLOUD_PROJECT/LOCATION/GOOGLE_GENAI_USE_VERTEXAI are RESERVED — never pass
  them; (3) do NOT pass GOOGLE_API_KEY (it makes the managed session service use the key's
  project 340835039228 and 403). Pass the embed key as GEMINI_EMBED_KEY instead (read only
  by tools/embeddings.py via config.EMBED_API_KEY); agent+sessions then run on Vertex.
  Staging bucket: gs://gen-lang-client-0882613061-devpath-staging.
- Atlas Network Access = 0.0.0.0/0 (required; dynamic cloud egress). Missing => SSL
  TLSV1_ALERT_INTERNAL_ERROR.
- Auth/profile/chat: auth.py (users coll, PBKDF2), app_data.py (profiles + chat_history).
  Cloud Run app gates on login. The API key's own project is 340835039228 (rotate post-event).

## Status
Scaffold complete + syntax-checked. MongoDB MCP integration DONE (Node v20 confirmed).
Seed corpus expanded to 128 curated CS/AI records (41 opportunities, 34 jobs, 23 trends,
30 programs), no dups. NOTE: deadlines/URLs are representative placeholders — verify before
public claims; example.com URLs are stand-ins. Deploy configs DONE: Cloud Run (Dockerfile
+ deploy/cloudrun_deploy.sh, hosts Streamlit) and Vertex AI Agent Engine (deploy/
agent_engine_deploy.sh CLI + deploy/agent_engine.py SDK). See DEPLOY.md. Remaining offered
step: draft Devpost submission + architecture diagram.
