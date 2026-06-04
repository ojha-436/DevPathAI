# 🧭 DevPath AI

**One profile, every opportunity — your AI copilot for learning, growth, and placement.**

DevPath AI is a personal copilot for **CS/AI students**. From a single profile, a team of
**Gemini**-powered agents (orchestrated with **Google ADK**) handles knowledge growth, field
trends, opportunity discovery (hackathons / fellowships / programs), higher-education
guidance, and job placement — unified by **MongoDB Atlas Vector Search** as semantic memory.

> Built for the Google Cloud Rapid Agent Hackathon.

## 🔗 Live

- **Dashboard (Cloud Run):** https://devpath-ai-840999400117.us-central1.run.app
- **Agent backend:** deployed on **Vertex AI Agent Engine**

## ✨ What it does

Create a profile once (interests, skills, level, goals) and ask things like
*"What should I focus on this month?"* — the orchestrator fans out to specialists and returns
one personalized, prioritized plan.

- 🏆 **Opportunities** — semantically matched hackathons, fellowships, scholarships, programs (with "why this fits you" + deadline alerts)
- 💼 **Skill Gap** — matches roles and shows the gap between your skills and market demand
- 📈 **Trends** — what's changing in your field
- 🎓 **Higher Ed** — research labs & programs matched to your interests
- 💬 **Persistent chat** + email/password login + saved profile

## 🏗️ Architecture

```
Student → Orchestrator (Google ADK, Gemini)
            ├── profile_agent      (the shared-memory spine)
            ├── opportunity_agent   ★ hackathons / fellowships / programs
            ├── career_agent        jobs + skill-gap
            ├── trends_agent        field trends
            ├── learning_agent      learning roadmap
            └── higher_ed_agent     grad school / labs
                        │
              MongoDB Atlas  ($vectorSearch + profile + chat history)
```

### MongoDB, used two ways
1. **Semantic memory** — Atlas Vector Search over a single `corpus` collection (opportunities,
   jobs, trends, programs) embedded with `gemini-embedding-001` (768-dim, cosine).
2. **MCP server** — the official `mongodb-mcp-server` attached to the orchestrator via ADK's
   `MCPToolset`, giving the agent live database tools.

## 🧰 Tech stack

**Language:** Python · **Agent framework:** Google ADK · **Model:** Gemini 3
(`gemini-3-flash-preview`) + `gemini-embedding-001` · **Database:** MongoDB Atlas
(Vector Search) · **MCP:** mongodb-mcp-server
· **Frontend:** Streamlit · **Cloud:** Vertex AI Agent Engine, Cloud Run, Cloud Build,
Secret Manager.

## 🚀 Run locally

```bash
python -m venv .venv && source .venv/bin/activate   # Python 3.10+ required
pip install -r requirements.txt
cp .env.example .env          # add GOOGLE_API_KEY + MONGODB_URI (Atlas)

python -m db.seed_data        # embed + load the corpus
python -m db.vector_index     # create the Atlas vector index (wait ~1 min)

streamlit run app.py          # dashboard (login → profile → chat)
python run_agent.py           # or chat with the agent in the terminal
```

## ☁️ Deploy

See **[DEPLOY.md](DEPLOY.md)** for Cloud Run (dashboard) and Vertex AI Agent Engine
(managed agent). Notes:
- Vector Search requires **MongoDB Atlas** (free M0 works); allow network access for cloud egress.
- Agent Engine requirements must include `google-cloud-aiplatform[adk,agent_engines]`, and you
  must **not** pass `GOOGLE_API_KEY` / reserved `GOOGLE_CLOUD_*` env vars to it.

## 📂 Layout

```
agents/         orchestrator + 6 specialist agents
tools/          embeddings, vector-search tools, MongoDB MCP wiring
db/             Mongo client, seed corpus, vector index
auth.py         email/password auth (hashed)
app_data.py     profile + chat-history store
app.py          Streamlit dashboard
deploy/         Cloud Run + Agent Engine deploy scripts
```

## 📄 License

[MIT](LICENSE) © 2026 Prince Kumar Ojha
