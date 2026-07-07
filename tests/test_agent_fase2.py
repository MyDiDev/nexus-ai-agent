import asyncio
from src.agent.core import create_agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

async def test_agent():
    print("Iniciando prueba del agente (Fase 2)...")
    try:
        agent = create_agent()
        print(f"[OK] Agente '{agent.name}' creado correctamente.")
        print(f"[OK] Modelo configurado: {agent.model.model}")
        print(f"[OK] Herramientas cargadas: {len(agent.tools)}")
        
        # Prueba simple sin tools
        session_service = InMemorySessionService()
        runner = Runner(agent=agent, app_name="test-app", session_service=session_service)
        session = await session_service.create_session(app_name="test-app", user_id="test", session_id="123")
        
        message = types.Content(role="user", parts=[types.Part(text="Responde solo con la palabra 'HOLA'")])
        
        print("Enviando mensaje de prueba al LLM...")
        response_text = ""
        async for event in runner.run_async(user_id="test", session_id="123", new_message=message):
            if event.is_final_response() and event.content and event.content.parts:
                response_text = event.content.parts[0].text
                break
        
        print(f"[AGENTE] Respuesta de Nexus: {response_text.strip()}")
        if "HOLA" in response_text.upper():
            print("[EXITO] Fase 2 superada exitosamente.")
        else:
            print("[ERROR] Fase 2: El agente respondió, pero no lo esperado.")
            
    except Exception as e:
        print(f"[ERROR] Error en la prueba: {e}")

if __name__ == "__main__":
    asyncio.run(test_agent())
