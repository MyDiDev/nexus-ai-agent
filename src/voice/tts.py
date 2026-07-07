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

import hashlib

AUDIO_CACHE_DIR = os.path.join(os.getcwd(), "config", "audio_cache")
os.makedirs(AUDIO_CACHE_DIR, exist_ok=True)

def speak(text: str, blocking: bool = True) -> None:
    if not VOICE_ENABLED or not text.strip():
        return
    
    try:
        from src.voice.player import play_audio
        
        # Generar hash MD5 del texto y la voz para usar como clave de caché
        cache_key = hashlib.md5(f"{VOICE_ID}_{text}".encode('utf-8')).hexdigest()
        cache_path = os.path.join(AUDIO_CACHE_DIR, f"{cache_key}.mp3")
        
        # Si el audio ya fue generado previamente, reproducirlo desde caché (ahorra créditos)
        if os.path.exists(cache_path):
            with open(cache_path, "rb") as f:
                cached_audio = f.read()
            play_audio([cached_audio], blocking=blocking)
            return

        # Si no está en caché, generar con ElevenLabs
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
        
        # Juntar los chunks, guardar en caché y reproducir
        audio_data = b"".join([chunk for chunk in audio_stream if chunk])
        with open(cache_path, "wb") as f:
            f.write(audio_data)
            
        play_audio([audio_data], blocking=blocking)
        
    except Exception as e:
        print(f"[Voice System Offline] {e}")
