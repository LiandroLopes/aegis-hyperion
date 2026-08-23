"""
Módulo de voz do STARK Ecosystem.

Três motores de TTS configuráveis via stark_config.json (campo "tts_engine"):

    - "sapi"   -> voz do sistema (SAPI5 no Windows; espeak-ng no Linux)
    - "edge"   -> voz neural gratuita via edge-tts (pt-BR-AntonioNeural etc.)
    - "custom" -> voz via API externa compatível com OpenAI TTS
                  (/audio/speech), configurável em tts_custom_url
    - "auto"   -> padrão: tenta edge (se o pacote estiver instalado),
                  depois sapi do sistema, depois espeak (Linux)

Vozes do SAPI no Windows já vêm instaladas (masculinas e femininas) e podem
ser selecionadas por tts_sapi_voice_index ou pela variável SAPI_VOICE_INDEX.

Edge-tts é gratuito e não exige chave de API; a saída neural tem qualidade
de estúdio. Para voz de outro provedor (OpenAI, ElevenLabs), aponte
tts_custom_url para o endpoint /audio/speech compatível com OpenAI.
"""

import os
import subprocess
import sys

# ---------------------------------------------------------------------------
# SAPI — voz do sistema (Windows) / espeak (Linux)
# ---------------------------------------------------------------------------

def _speak_sapi(text: str, voice: str = None, cfg: dict = None,
                timeout: float = 10.0) -> bool:
    """Fala usando a voz do sistema:
    - Windows: PowerShell via SAPI SpVoice (grátis, vozes já instaladas)
    - Linux:   espeak-ng como fallback
    """
    try:
        if sys.platform == "win32":
            import ctypes as _ct
            ps = (
                "Add-Type -AssemblyName System.Speech; "
                "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                "$s.Speak([Console]::In.ReadToEnd())"
            )
            p = subprocess.run(
                ["powershell", "-NoProfile", "-NonInteractive",
                 "-Command", ps],
                input=text, capture_output=True,
                timeout=timeout, encoding="utf-8", errors="replace",
                text=True,
            )
            return p.returncode == 0
        return _speak_espeak(text, voice=voice)
    except Exception:
        return False


def _speak_espeak(text: str, voice: str = None, cfg: dict = None,
                  timeout: float = 10.0) -> bool:
    """Fallback para espeak-ng (Linux)."""
    try:
        cmd = ["espeak-ng"]
        if voice:
            cmd += ["-v", voice]
        elif cfg and cfg.get("edge_tts_voice"):
            cmd += ["-v", cfg["edge_tts_voice"][:5]]  # usa sufixo, ex.: pt-BR
        else:
            cmd += ["-v", "pt"]
        cmd.append(text)
        res = subprocess.run(cmd, capture_output=True, timeout=timeout)
        return res.returncode == 0
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Edge-TTS — voz neural gratuita (Microsoft)
# ---------------------------------------------------------------------------

def _speak_edge_tts(text: str, voice: str = None, cfg: dict = None,
                    timeout: float = 60.0) -> bool:
    """Gera áudio neural gratuito via edge-tts e reproduz com player simples."""
    try:
        import edge_tts
        v = voice or (cfg or {}).get("edge_tts_voice") or "pt-BR-AntonioNeural"
        mp3 = "/tmp/stark_voice.mp3" if sys.platform != "win32" else \
            os.path.join(os.environ.get("TEMP", "C:\\Windows\\Temp"),
                         "stark_voice.mp3")
        import asyncio
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = None
        if loop is not None and loop.is_running():
            # chamada assíncrona dentro de app assíncrono
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor(1) as ex:
                fut = ex.submit(
                    asyncio.run, _edge_generate(text, v, mp3, timeout))
            fut.result(timeout)
        else:
            asyncio.run(_edge_generate(text, v, mp3, timeout))
        return _play_audio(mp3)
    except Exception:
        return False


async def _edge_generate(text: str, voice: str, out: str,
                         timeout: float) -> None:
    import edge_tts
    c = edge_tts.Communicate(text, voice)
    await c.save(out)


def _play_audio(path: str) -> bool:
    """Reproduz um arquivo de áudio com o player nativo de cada plataforma."""
    import shutil
    try:
        if sys.platform == "win32":
            import ctypes as _ct
            # reproduz sem esperar (não bloqueia o agente)
            _ct.windll.winmm.mciSendStringW(  # noqa: BLE005
                f'open "{path}" type MPEGVideo alias stark', None, 0, 0)
            _ct.windll.winmm.mciSendStringW("play stark", None, 0, 0)
            return True
        if sys.platform == "darwin" and shutil.which("afplay"):
            subprocess.run(["afplay", path], capture_output=True,
                           timeout=60)
            return True
        if shutil.which("mpv"):
            subprocess.run(["mpv", "--no-video", path],
                           capture_output=True, timeout=60)
            return True
        if shutil.which("ffplay"):
            subprocess.run(["ffplay", "-autoexit", "-nodisp", path],
                           capture_output=True, timeout=60)
            return True
        if shutil.which("aplay"):
            subprocess.run(["aplay", path], capture_output=True,
                           timeout=60)
            return True
        return False
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Custom API — qualquer provedor TTS compatível com OpenAI /audio/speech
# ---------------------------------------------------------------------------

def _speak_custom_api(text: str, voice: str = None, cfg: dict = None,
                      timeout: float = 60.0) -> bool:
    """Envia o texto para uma API TTS compatível com OpenAI e reproduz."""
    try:
        cfg = cfg or {}
        import requests as _requests
        url = (cfg.get("tts_custom_url") or
               os.environ.get("TTS_CUSTOM_URL", "")).rstrip("/")
        if not url:
            return False
        api_key = (cfg.get("tts_custom_api_key") or
                   os.environ.get("TTS_CUSTOM_API_KEY", ""))
        model = (cfg.get("tts_custom_model") or
                 os.environ.get("TTS_CUSTOM_MODEL", "tts-1"))
        v = voice or cfg.get("tts_custom_voice") or "alloy"
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        r = _requests.post(url + "/audio/speech", headers=headers, json={
            "model": model, "voice": v, "input": text,
        }, timeout=timeout, stream=True)
        if r.status_code != 200:
            return False
        mp3 = "/tmp/stark_voice_api.mp3" if sys.platform != "win32" else \
            os.path.join(os.environ.get("TEMP", "C:\\Windows\\Temp"),
                         "stark_voice_api.mp3")
        with open(mp3, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
        return _play_audio(mp3)
    except Exception:
        return False


# ---------------------------------------------------------------------------
# API pública
# ---------------------------------------------------------------------------

def get_available_voices():
    """Lista as vozes disponíveis do edge-tts (ou do sistema)."""
    out = []
    try:
        import asyncio
        import edge_tts

        async def _list():
            for v in await edge_tts.list_voices():
                if v.get("Locale", "").startswith("pt"):
                    out.append(f"{v['ShortName']}  ({v.get('Gender', '?')})")

        try:
            asyncio.run(_list())
        except RuntimeError:
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor(1) as ex:
                out.extend(ex.submit(asyncio.run, _list()).result())
    except ImportError:
        out.append("(instale edge-tts para vozes neurais: pip install edge-tts)")
    return out


def speak(text: str, cfg: dict = None, voice: str = None):
    """Fala o texto usando o motor configurado (auto/edge/sapi/custom)."""
    cfg = cfg or {}
    if not cfg.get("use_voice", True):
        return
    engine = (cfg.get("tts_engine") or "auto").lower()
    ok = False
    if engine == "custom":
        ok = _speak_custom_api(text, voice=voice, cfg=cfg)
    elif engine == "edge":
        ok = _speak_edge_tts(text, voice=voice, cfg=cfg)
    elif engine == "sapi":
        ok = _speak_sapi(text, voice=voice, cfg=cfg)
    else:  # auto
        try:
            import edge_tts  # noqa: F401
            ok = _speak_edge_tts(text, voice=voice, cfg=cfg)
        except ImportError:
            ok = _speak_sapi(text, voice=voice, cfg=cfg)
    if not ok:
        # último fallback silencioso: nada a fazer
        return


if __name__ == "__main__":
    speak("Olá, senhor. Todos os sistemas estão prontos.", cfg={"use_voice": True})
    print("Voices:", get_available_voices()[:5])
