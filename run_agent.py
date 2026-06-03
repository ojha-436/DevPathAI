"""Quick CLI to chat with the DevPath orchestrator (no UI).

Usage:  python run_agent.py
Type a message; Ctrl-C to quit.

NOTE: ADK's Runner/session API has shifted slightly across versions. If a call
signature errors, check `adk --version` and the docs; the shape below targets
recent google-adk releases.
"""
import asyncio

from google.genai import types
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

import config
from agents.orchestrator import root_agent

APP = "devpath"


async def chat_loop():
    session_service = InMemorySessionService()
    runner = Runner(agent=root_agent, app_name=APP, session_service=session_service)
    uid, sid = config.DEFAULT_USER, "cli-session"

    # create_session is async in recent versions; fall back to sync if needed.
    try:
        await session_service.create_session(app_name=APP, user_id=uid, session_id=sid)
    except TypeError:
        session_service.create_session(app_name=APP, user_id=uid, session_id=sid)

    print("DevPath AI ready. Try: 'I'm a 3rd-year CS student into ML, aiming for a research internship.'\n")
    while True:
        text = input("you > ").strip()
        if not text:
            continue
        message = types.Content(role="user", parts=[types.Part(text=text)])
        async for event in runner.run_async(user_id=uid, session_id=sid, new_message=message):
            if event.is_final_response() and event.content and event.content.parts:
                print(f"\ndevpath > {event.content.parts[0].text}\n")


if __name__ == "__main__":
    try:
        asyncio.run(chat_loop())
    except KeyboardInterrupt:
        print("\nbye!")
