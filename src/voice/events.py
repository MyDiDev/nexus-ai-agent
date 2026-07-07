# src/voice/events.py
from src.voice.tts import speak

def on_task_complete(task_summary: str) -> None:
    speak(f"Tarea completada. {task_summary}")

def on_critical_action(action_description: str) -> None:
    speak(f"Atención. Estoy a punto de {action_description}. Por favor confirma.")

def on_error(error_description: str) -> None:
    speak(f"He detectado un error. {error_description}")

def on_greeting() -> None:
    speak("Hola. Soy Nexus, tu agente autónomo. En qué puedo ayudarte hoy?")
