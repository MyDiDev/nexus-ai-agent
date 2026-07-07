# src/voice/tts.py
import os
from elevenlabs import ElevenLabs, VoiceSettings
from dotenv import load_dotenv

load_dotenv()

_client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))

# Usamos la voz 'Callum' (deep, professional, authoritative) o 'Rachel' por defecto si no hay en .env
# Callum ID: N2lVS1w4EtoT3dr4eOWO
VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID")
if not VOICE_ID:
    VOICE_ID = "N2lVS1w4EtoT3dr4eOWO" 

VOICE_ENABLED = os.getenv("VOICE_ENABLED", "true").lower() == "true"

def speak(text: str, blocking: bool = True) -> None:
    if not VOICE_ENABLED or not text.strip():
        return
    try:
        # Configuraciones ajustadas para un tono mucho más profesional y estable, menos expresivo/genérico
        audio_stream = _client.text_to_speech.convert(
            voice_id=VOICE_ID,
            text=text,
            model_id="eleven_multilingual_v2",
            voice_settings=VoiceSettings(
                stability=0.75,         # Mayor estabilidad para que suene serio
                similarity_boost=0.75,  # Más cercano a la voz base original
                style=0.0,              # Sin exageraciones de estilo
                use_speaker_boost=True
            ),
            output_format="mp3_44100_128" # Mayor calidad de audio (128kbps)
        )
        from src.voice.player import play_audio
        play_audio(audio_stream, blocking=blocking)
    except Exception as e:
        print(f"[Voice System Offline] {e}")
