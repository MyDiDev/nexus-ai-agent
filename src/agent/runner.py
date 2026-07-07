# src/agent/runner.py
import asyncio
import uuid
import warnings
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from src.agent.core import create_agent

# Suprimir warnings experimentales de ADK para mantener la terminal limpia
warnings.filterwarnings("ignore", category=UserWarning)

APP_NAME = "ai-agent"

async def run_agent_turn(user_input: str, session_id: str = None, on_tool_call=None):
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

    # Consumir el generador completamente para evitar GeneratorExit / OpenTelemetry Context errors
    async for event in runner.run_async(
        user_id="local_user", session_id=session_id, new_message=message
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                # Interceptar llamadas a herramientas (function calls)
                if hasattr(part, "function_call") and part.function_call:
                    if on_tool_call:
                        on_tool_call(part.function_call.name, part.function_call.args)
                        
        if event.is_final_response():
            if event.content and event.content.parts:
                # Solo extraer el texto, las function calls no tienen text
                for part in event.content.parts:
                    if hasattr(part, "text") and part.text:
                        response_text += part.text

    return response_text, session_id
