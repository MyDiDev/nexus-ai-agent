# src/voice/player.py
import io
import os
import time
import threading

# Ocultar el mensaje de bienvenida de pygame para mantener la terminal limpia
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'
import pygame

# Inicializar el mixer de audio
try:
    pygame.mixer.init()
except Exception as e:
    print(f"[Audio System] Falló la inicialización del motor de audio: {e}")

def play_audio(audio_stream, blocking: bool = True) -> None:
    """Reproduce un stream de audio de forma nativa en memoria sin depender de reproductores externos."""
    
    # Consumir el generador y juntarlo todo en memoria
    audio_data = b"".join([chunk for chunk in audio_stream if chunk])
    
    if not audio_data:
        return

    def _play():
        try:
            # Cargar el MP3 directamente desde la memoria
            audio_io = io.BytesIO(audio_data)
            pygame.mixer.music.load(audio_io)
            pygame.mixer.music.play()
            
            # Mantener el hilo vivo mientras se reproduce
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
                
        except Exception as e:
            print(f"[Audio Player] Error reproduciendo el audio: {e}")
            
    if blocking:
        _play()
    else:
        # Hilo demonio para que no bloquee el cierre del programa si el usuario sale
        threading.Thread(target=_play, daemon=True).start()
