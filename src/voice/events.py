# src/voice/events.py
from src.voice.tts import speak

def on_task_complete(task_summary: str) -> None:
    speak(f"Task completed. {task_summary}")

def on_critical_action(action_description: str) -> None:
    speak(f"Attention. I am about to {action_description}. Please confirm.")

def on_error(error_description: str) -> None:
    speak(f"I have detected an error. {error_description}")

def on_greeting() -> None:
    speak("Hello. I am Nexus, your autonomous system. How may I assist you today?")
