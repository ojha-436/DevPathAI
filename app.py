"""DevPath AI dashboard (Streamlit) — with login, profile, and persistent chat.

Run:  streamlit run app.py

- Login / sign-up (email + password, hashed) gates the whole app.
- The sidebar holds the student's full profile (name, college, degree, interests...).
- The Ask tab is a persistent chat with the ADK multi-agent orchestrator (history in Mongo).
- The dashboard tabs call vector search directly for fast, deterministic panels.
"""
import asyncio

import pandas as pd
import streamlit as st
from google.genai import types
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

import config
import auth
import app_data
from agents.orchestrator import root_agent
from tools.mongo_tools import find_opportunities, find_jobs, find_trends, find_programs

st.set_page_config(page_title="DevPath AI", page_icon="🧭", layout="wide")
APP = "devpath"


# ---------------- ADK runner (cached, per-process) ----------------
@st.cache_resource
def get_runner():
    return Runner(agent=root_agent, app_name=APP, session_service=InMemorySessionService())


def ask_agent(user_id: str, text: str) -> str:
    runner = get_runner()
    sid = f"ui-{user_id}"
    # ensure a session exists for this user (idempotent best-effort)
    try:
        asyncio.run(
            runner.session_service.create_session(app_name=APP, user_id=user_id, session_id=sid)
        )
    except Exception:
        pass

    message = types.Content(role="user", parts=[types.Part(text=text)])
    out = []

    async def _run():
        async for event in runner.run_async(user_id=user_id, session_id=sid, new_message=message):
            if event.is_final_response() and event.content and event.content.parts:
                for p in event.content.parts:
                    if getattr(p, "text", None):
                        out.append(p.text)

    asyncio.run(_run())
    return "\n".join(out) if out else "(no response)"


# ---------------- Auth gate ----------------
if "user" not in st.session_state:
    st.session_state.user = None


def login_view():
    st.title("🧭 DevPath AI")
    st.caption("Your CS/AI student copilot — knowledge, opportunities, and placement in one agent.")
    tab_login, tab_signup = st.tabs(["Log in", "Sign up"])

    with tab_login:
        email = st.text_input("Email", key="li_email")
        pw = st.text_input("Password", type="password", key="li_pw")
        if st.button("Log in", type="primary"):
            ok, user = auth.login(email, pw)
            if ok:
                st.session_state.user = user
                st.rerun()
            else:
                st.error("Invalid email or password.")

    with tab_signup:
        name = st.text_input("Full name", key="su_name")
        email = st.text_input("Email", key="su_email")
        pw = st.text_input("Password (min 6 chars)", type="password", key="su_pw")
        if st.button("Create account", type="primary"):
            ok, msg = auth.signup(email, pw, name)
            (st.success if ok else st.error)(msg)


if not st.session_state.user:
    login_view()
    st.stop()

USER = st.session_state.user["email"]
USER_NAME = st.session_state.user["name"]


# ---------------- Sidebar: identity + profile ----------------
st.sidebar.title("🧭 DevPath AI")
st.sidebar.write(f"👤 **{USER_NAME}**")
st.sidebar.caption(USER)
if st.sidebar.button("Log out"):
    st.session_state.user = None
    st.rerun()

profile = app_data.get_user_profile(USER)

with st.sidebar.form("profile_form"):
    st.subheader("Your profile")
    name = st.text_input("Name", profile.get("name", USER_NAME))
    college = st.text_input("College / University", profile.get("college", ""))
    degree = st.text_input("Degree", profile.get("degree", "B.Tech CSE"))
    year = st.text_input("Year", profile.get("year", "3rd"))
    field = st.text_input("Field of interest", profile.get("field", "Machine Learning"))
    interests = st.text_input("Interests", ", ".join(profile.get("interests", [])) or "ML, LLM agents")
    skills = st.text_input("Skills", ", ".join(profile.get("skills", [])) or "Python, basic ML")
    goals = st.text_area("Goals", profile.get("goals", "Research internship + top hackathons"))
    if st.form_submit_button("Save profile"):
        app_data.upsert_user_profile(USER, name, USER, college, degree, year, field, interests, skills, goals)
        st.success("Profile saved.")
        st.rerun()

query = f"{profile.get('field','')} {', '.join(profile.get('interests', []))}. Goals: {profile.get('goals','')}"

# ---------------- Main tabs ----------------
st.title(f"Welcome, {USER_NAME.split()[0]} 👋")
tab_chat, tab_opps, tab_career, tab_trends, tab_higher = st.tabs(
    ["💬 Ask", "🏆 Opportunities", "💼 Skill Gap", "📈 Trends", "🎓 Higher Ed"]
)

with tab_chat:
    col1, col2 = st.columns([4, 1])
    col1.write("Ask anything — e.g. **\"What should I focus on this month?\"**")
    if col2.button("🗑️ Clear chat"):
        app_data.clear_history(USER)
        st.rerun()

    for m in app_data.load_history(USER):
        with st.chat_message(m["role"]):
            st.markdown(m["text"])

    if prompt := st.chat_input("Message DevPath AI..."):
        app_data.save_message(USER, "user", prompt)
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Thinking across all agents..."):
                reply = ask_agent(USER, prompt)
                st.markdown(reply)
        app_data.save_message(USER, "assistant", reply)
        st.rerun()

with tab_opps:
    st.subheader("Matched opportunities")
    if not profile:
        st.info("Fill in your profile in the sidebar to get personalized matches.")
    for o in find_opportunities(query, limit=6):
        st.markdown(
            f"**{o.get('title')}** · _{o.get('type')}_ · deadline {o.get('deadline','—')}  \n"
            f"score `{o.get('score',0):.3f}` · [{o.get('url','')}]({o.get('url','')})"
        )

with tab_career:
    st.subheader("Roles & skill gap")
    have = set(s.lower() for s in profile.get("skills", []))
    rows = []
    for j in find_jobs(query, limit=5):
        req = j.get("required_skills", [])
        missing = [s for s in req if s.lower() not in have]
        rows.append({"role": j.get("title"), "company": j.get("company"),
                     "missing skills": ", ".join(missing) or "none 🎉"})
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True)

with tab_trends:
    st.subheader("What's changing in your field")
    for t in find_trends(query, limit=5):
        st.markdown(f"**{t.get('title')}** ({t.get('date','')}) — {t.get('text','')}")

with tab_higher:
    st.subheader("Programs & labs")
    for p in find_programs(query, limit=5):
        st.markdown(
            f"**{p.get('university')} · {p.get('lab')}** — {', '.join(p.get('research_areas', []))}  \n"
            f"[{p.get('url','')}]({p.get('url','')})"
        )
