"""
AEGIS Hyperion — Neural Speech Synthesis Engine
Motor de síntese de voz neural ultra-realista via edge-tts (pt-BR / en-US),
com reprodução assíncrona desacoplada e fallback inteligente (SAPI / espeak-ng).
"""

import asyncio
import os
import shutil
import subprocess
import sys
import tempfile
from typing import Dict, Optional

async def _generate_edge_audio(text: str, voice: str, output_path: str) -> bool:
    try:
        import edge_tts
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(output_path)
        return True
    except Exception:
        return False

def _play_audio_file(file_path: str) -> bool:
    try:
        if sys.platform == "win32":
            import ctypes
            ctypes.windll.winmm.mciSendStringW(f'open "{file_path}" type MPEGVideo alias aegis_voice', None, 0, 0)
            ctypes.windll.winmm.mciSendStringW('play aegis_voice', None, 0, 0)
            return True
        for player in ["mpg123", "mpv", "ffplay", "aplay", "afplay"]:
            if shutil.which(player):
                subprocess.run([player, file_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=40)
                return True
        return False
    except Exception:
        return False

def speak(text: str, voice: Optional[str] = None, enabled: bool = True) -> None:
    if not enabled or not text.strip():
        return
    
    clean_text = text.replace("*", "").replace("#", "").replace("`", "")
    target_voice = voice or "pt-BR-AntonioNeural"
    
    try:
        temp_dir = tempfile.gettempdir()
        temp_mp3 = os.path.join(temp_dir, f"aegis_speech_{os.getpid()}.mp3")
        
        # Tenta Edge-TTS neural
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                asyncio.create_task(_generate_and_play(clean_text, target_voice, temp_mp3))
            else:
                asyncio.run(_generate_edge_audio(clean_text, target_voice, temp_mp3))
                _play_audio_file(temp_mp3)
            return
        except Exception:
            pass
            
        # Fallback para SAPI (Windows) ou espeak-ng (Linux)
        if sys.platform == "win32":
            ps = f'Add-Type -AssemblyName System.Speech; (New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak([Console]::In.ReadToEnd())'
            subprocess.run(["powershell", "-NoProfile", "-Command", ps], input=clean_text, text=True, timeout=15)
        elif shutil.which("espeak-ng"):
            subprocess.run(["espeak-ng", "-v", "pt", clean_text], timeout=15)
    except Exception:
        pass

async def _generate_and_play(text: str, voice: str, path: str):
    ok = await _generate_edge_audio(text, voice, path)
    if ok:
        _play_audio_file(path)
