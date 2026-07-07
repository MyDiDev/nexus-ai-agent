# src/voice/tts.py
import os
from elevenlabs import ElevenLabs, VoiceSettings
from dotenv import load_dotenv

load_dotenv()

_client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))
VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID")
VOICE_ENABLED = os.getenv("VOICE_ENABLED", "true").lower() == "true"

def speak(text: str, blocking: bool = True) -> None:
    if not VOICE_ENABLED or not text.strip():
        return
    try:
        audio_stream = _client.text_to_speech.convert(
            voice_id=VOICE_ID,
            text=text,
            model_id="eleven_multilingual_v2",
            voice_settings=VoiceSettings(
                stability=0.5,
                similarity_boost=0.8,
                style=0.2,
                use_speaker_boost=True
            ),
            output_format="mp3_22050_32"
        )
        from src.voice.player import play_audio
        play_audio(audio_stream, blocking=blocking)
    except Exception as e:
        print(f"[TTS Error] {e}")
