# src/agent/runner.py
import asyncio
import uuid
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from src.agent.core import create_agent

APP_NAME = "ai-agent"

async def run_agent_turn(user_input: str, session_id: str = None):
    """Ejecuta un turno del agente con el input del usuario."""
    if session_id is None:
        session_id = str(uuid.uuid4())

    agent = create_agent()
    session_service = InMemorySessionService()
    runner = Runner(agent=agent, app_name=APP_NAME, session_service=session_service)

    session = await session_service.create_session(
        app_name=APP_NAME, user_id="local_user", session_id=session_id
    )

    message = types.Content(role="user", parts=[types.Part(text=user_input)])
    response_text = ""

    async for event in runner.run_async(
        user_id="local_user", session_id=session_id, new_message=message
    ):
        if event.is_final_response():
            if event.content and event.content.parts:
                response_text = event.content.parts[0].text
                break

    return response_text, session_id
