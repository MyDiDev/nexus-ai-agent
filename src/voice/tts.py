# src/voice/tts.py
import os
from elevenlabs import ElevenLabs, VoiceSettings
from dotenv import load_dotenv

load_dotenv()

_client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))

VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID")
if not VOICE_ID:
    VOICE_ID = "N2lVS1w4EtoT3dr4eOWO" 

VOICE_ENABLED = os.getenv("VOICE_ENABLED", "true").lower() == "true"

import hashlib

AUDIO_CACHE_DIR = os.path.join(os.getcwd(), "config", "audio_cache")
os.makedirs(AUDIO_CACHE_DIR, exist_ok=True)

def speak(text: str, blocking: bool = True) -> None:
    if not VOICE_ENABLED or not text.strip():
        return
    
    try:
        from src.voice.player import play_audio

        cache_key = hashlib.md5(f"{VOICE_ID}_{text}".encode('utf-8')).hexdigest()
        cache_path = os.path.join(AUDIO_CACHE_DIR, f"{cache_key}.mp3")

        if os.path.exists(cache_path):
            with open(cache_path, "rb") as f:
                cached_audio = f.read()
            play_audio([cached_audio], blocking=blocking)
            return

        audio_stream = _client.text_to_speech.convert(
            voice_id=VOICE_ID,
            text=text,
            model_id="eleven_multilingual_v2",
            voice_settings=VoiceSettings(
                stability=0.75,
                similarity_boost=0.75,
                style=0.0,
                use_speaker_boost=True
            ),
            output_format="mp3_44100_128"
        )
        
        audio_data = b"".join([chunk for chunk in audio_stream if chunk])
        with open(cache_path, "wb") as f:
            f.write(audio_data)
            
        play_audio([audio_data], blocking=blocking)
        
    except Exception as e:
        print(f"[Voice System Offline] {e}")
