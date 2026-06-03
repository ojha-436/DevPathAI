# 🧭 DevPath AI — CS/AI Student Copilot

A single agent that **knows you, grows you, and places you.** Built for the Google Cloud
Rapid Agent Hackathon: **Gemini** brain · **Google ADK** multi-agent orchestration ·
**MongoDB Atlas Vector Search** as the semantic superpower.

> One profile (shared memory in MongoDB) → many specialist agents → one personalized plan.

## Architecture

```
Student → Orchestrator (ADK root, Gemini)
            ├─ profile_agent     → builds/updates the shared profile (the spine)
            ├─ opportunity_agent → hackathons / fellowships / programs   ★ HERO
            ├─ career_agent      → jobs + skill-gap + placement
            ├─ trends_agent      → recent CS/AI trends
            ├─ learning_agent    → week-by-week learning roadmap
            └─ higher_ed_agent   → grad school / labs / research path
                         │
                MongoDB Atlas  ($vectorSearch + profile store)  ← the superpower
```

## Project layout
```
config.py              env + constants
tools/embeddings.py    Gemini embeddings (docs + queries)
tools/mongo_tools.py   ADK tool fns: vector search per corpus + profile read/write
db/mongo_client.py     shared Mongo client
db/sample_data.py      starter CS/AI corpus (expand to ~200)
db/seed_data.py        embed + load corpus           → python -m db.seed_data
db/vector_index.py     create Atlas vector indexes    → python -m db.vector_index
agents/*.py            orchestrator + 6 specialists (root_agent in orchestrator.py)
run_agent.py           CLI chat tester
app.py                 Streamlit dashboard
```

## Setup (≈15 min)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then fill in GOOGLE_API_KEY + MONGODB_URI (Atlas!)

python -m db.seed_data        # embed + load the corpus
python -m db.vector_index     # create vector search indexes (wait ~1 min)

python run_agent.py           # test the agent in the terminal
streamlit run app.py          # launch the dashboard
adk web                       # (optional) ADK's built-in agent UI — great for the demo graph
```

## Demo flow (for the 3-min video)
1. Fill the sidebar profile → it's embedded into MongoDB.
2. **Ask tab:** "What should I focus on this month?" → orchestrator fans out to specialists.
3. Walk the **Opportunities / Skill Gap / Trends / Higher Ed** tabs — all personalized via vector search.
4. Show `adk web` graph + a `$vectorSearch` query for the "under the hood" beat.

## Notes & gotchas
- **Vector Search needs MongoDB Atlas** (not local mongod). Free M0 tier is enough.
- Set `GEMINI_MODEL` to your Gemini 3 model id once you have access; `gemini-2.0-flash` is the fast fallback.
- **MongoDB-as-MCP (DONE):** the orchestrator attaches the official `mongodb-mcp-server`
  via ADK's `MCPToolset` (`tools/mongo_mcp.py`), giving the agent live DB tools
  (find/aggregate/list-collections/count/insert) over stdio. Enable with
  `ENABLE_MONGODB_MCP=true` in `.env` (needs Node/`npx`). The custom Atlas Vector Search
  tools remain the predictable path for the demo — present BOTH in the writeup:
  "MongoDB powers the agent two ways — as an MCP server for live data ops, and as the
  semantic memory via Atlas Vector Search."
- ADK's Runner/session API shifts across versions — if a signature errors, check `adk --version`.

## 10-day plan
See the day-by-day in the chat that generated this scaffold. Hard cut line if behind:
ship **profile + opportunity + career + dashboard** fully working, keep the others light,
and **never sacrifice the demo video.**
```
```
