import os
from dotenv import load_dotenv
from src.voice.tts import speak
from src.voice.events import on_greeting

def test_tts():
    print("Iniciando prueba de TTS (Fase 4)...")
    load_dotenv()
    
    if os.getenv("VOICE_ENABLED", "true").lower() != "true":
        print("La voz está desactivada en .env (VOICE_ENABLED=false).")
        return
        
    try:
        print("Enviando texto a ElevenLabs y reproduciendo audio...")
        # Generar el audio de saludo (bloqueante para la prueba)
        speak("Hola. Esta es una prueba del sistema de voz, fase 4 completada.", blocking=True)
        print("[EXITO] Audio generado y reproducido correctamente.")
    except Exception as e:
        print(f"[ERROR] Hubo un problema con TTS: {e}")

if __name__ == "__main__":
    test_tts()
