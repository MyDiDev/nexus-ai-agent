# src/voice/player.py
import tempfile
import os
import threading

def play_audio(audio_stream, blocking: bool = True) -> None:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
        tmp_path = tmp_file.name
        for chunk in audio_stream:
            if chunk:
                tmp_file.write(chunk)
    
    def _play():
        try:
            os.startfile(tmp_path)  # Windows
        except Exception as e:
            print(f"[Audio Player] Error: {e}")
        finally:
            import time
            time.sleep(5)
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except:
                    pass
    
    if blocking:
        _play()
    else:
        threading.Thread(target=_play, daemon=True).start()
