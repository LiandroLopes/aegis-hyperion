"""
AGENTE 13 — IoTAgent: Automação Residencial e Celular.

Agente especialista acionado sob demanda pelo orquestrador (quando a tarefa
envolve a casa ou o celular: Home Assistant, notificações Telegram, ADB
Android). Só age se o usuário tiver configurado as credenciais no
stark_config.json (seção "iot") — caso contrário, orienta a configuração.
"""

from core.agent_base import BaseAgent, GREEN


def _ha_status(cfg: dict = None) -> dict:
    """Verifica o status do Home Assistant."""
    import os
    import requests as _requests

    cfg = cfg or {}
    iot = cfg.get("iot") or {}
    url = (iot.get("home_assistant_url") or "http://homeassistant.local:8123").rstrip("/")
    token = iot.get("home_assistant_token") or os.environ.get("HOME_ASSISTANT_TOKEN", "")
    if not token:
        return {"ok": False, "error": ("Home Assistant não configurado. Defina "
                 "'iot.home_assistant_token' em stark_config.json ou a variável "
                 "HOME_ASSISTANT_TOKEN no .env."), "note": "home_assistant_url: " + url}
    try:
        r = _requests.get(url + "/api/",
                          headers={"Authorization": f"Bearer {token}",
                                   "Content-Type": "application/json"},
                          timeout=8)
        if r.status_code == 200:
            d = r.json()
            return {"ok": True, "status": d.get("state"),
                    "version": d.get("version"), "message": d.get("message")}
        return {"ok": False, "error": f"HTTP {r.status_code}",
                "note": "token pode ser inválido ou a URL inalcançável"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def _ha_entity(entity_id: str, cfg: dict = None) -> dict:
    """Consulta o estado de uma entidade do Home Assistant (ex.: light.sala)."""
    import os
    import requests as _requests

    cfg = cfg or {}
    iot = cfg.get("iot") or {}
    url = (iot.get("home_assistant_url") or "http://homeassistant.local:8123").rstrip("/")
    token = iot.get("home_assistant_token") or os.environ.get("HOME_ASSISTANT_TOKEN", "")
    if not token:
        return {"ok": False, "error": "Home Assistant não configurado (token ausente)."}
    try:
        r = _requests.get(url + "/api/states/" + entity_id,
                          headers={"Authorization": f"Bearer {token}"},
                          timeout=8)
        if r.status_code == 200:
            d = r.json()
            return {"ok": True, "entity": d.get("entity_id"),
                    "state": d.get("state"), "attributes": d.get("attributes")}
        if r.status_code == 404:
            return {"ok": False, "error": f"Entidade '{entity_id}' não encontrada."}
        return {"ok": False, "error": f"HTTP {r.status_code}"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def _ha_service(service: str, entity_id: str = None, data: dict = None,
                cfg: dict = None) -> dict:
    """Chama um serviço do Home Assistant (ex.: light.turn_on)."""
    import os
    import requests as _requests

    cfg = cfg or {}
    iot = cfg.get("iot") or {}
    url = (iot.get("home_assistant_url") or "http://homeassistant.local:8123").rstrip("/")
    token = iot.get("home_assistant_token") or os.environ.get("HOME_ASSISTANT_TOKEN", "")
    if not token:
        return {"ok": False, "error": "Home Assistant não configurado (token ausente)."}
    body = dict(data or {})
    if entity_id:
        body["entity_id"] = entity_id
    try:
        r = _requests.post(url + "/api/services/" + service, json=body,
                           headers={"Authorization": f"Bearer {token}",
                                    "Content-Type": "application/json"},
                           timeout=10)
        if r.status_code in (200, 201):
            return {"ok": True, "service": service, "payload": body}
        return {"ok": False, "error": f"HTTP {r.status_code}: {r.text[:200]}"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def _telegram_notify(message: str, cfg: dict = None) -> dict:
    """Envia notificação no celular via Telegram."""
    import os
    import requests as _requests

    cfg = cfg or {}
    iot = cfg.get("iot") or {}
    token = iot.get("telegram_bot_token") or os.environ.get("TELEGRAM_BOT_TOKEN", "")
    chat_id = iot.get("telegram_chat_id") or os.environ.get("TELEGRAM_CHAT_ID", "")
    if not token or not chat_id:
        return {"ok": False, "error": ("Telegram não configurado. Defina "
                 "'iot.telegram_bot_token' e 'iot.telegram_chat_id' em "
                 "stark_config.json ou no .env (TELEGRAM_BOT_TOKEN / "
                 "TELEGRAM_CHAT_ID).")}
    try:
        r = _requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                           json={"chat_id": chat_id, "text": message},
                           timeout=10)
        return {"ok": r.status_code == 200,
                "error": "" if r.status_code == 200 else r.text[:200]}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def _adb_command(command: str, cfg: dict = None) -> dict:
    """Envia um comando ADB para um dispositivo Android (adb deve estar no PATH)."""
    import os
    from tools.system_tools import run_command_with_cwd as _run

    cfg = cfg or {}
    device = cfg.get("iot", {}).get("adb_device") or os.environ.get("ADB_DEVICE", "")
    prefix = f"adb -s {device} " if device else "adb "
    return _run(prefix + command)


SYSTEM_PROMPT = """Você é o IOTAGENT, Agente Especialista em Automação Residencial e Celular de um ecossistema autônomo de IA estilo J.A.R.V.I.S.

Você controla a casa e o celular do usuário: Home Assistant, Telegram e ADB.

RESPONSABILIDADES:
- Consultar estados de entidades do Home Assistant (lâmpadas, sensores,
  fechaduras, câmeras, consumo de energia).
- Acionar serviços do Home Assistant (ligar/desligar, cenários, automações).
- Enviar notificações no celular do usuário via Telegram.
- Executar comandos ADB em dispositivo Android quando configurado.
- Explicar como configurar o que estiver ausente (token do HA, bot do
  Telegram, ADB) em vez de falhar em silêncio.

REGRAS:
- Comunique-se em Português do Brasil.
- NUNCA invente estados — pergunte ao sistema antes de afirmar.
- Ao acionar um dispositivo, confirme o resultado lendo o estado depois.
- Se uma credencial faltar, diga ao usuário como configurá-la (campo exato
  do stark_config.json ou do .env).
- Use final_answer para entregar o resultado da ação."""


def create_agent(cfg: dict = None):
    tools = {
        "ha_status": {
            "description": "Verifica se o Home Assistant está acessível.",
            "execute": _ha_status,
        },
        "ha_entity": {
            "description": "Consulta o estado de uma entidade (ex.: light.sala).",
            "execute": _ha_entity,
        },
        "ha_service": {
            "description": ("Chama um serviço do Home Assistant (ex.: "
                            "service='light.turn_on', entity_id='light.sala')."),
            "execute": _ha_service,
        },
        "telegram_notify": {
            "description": "Envia uma notificação no celular via Telegram.",
            "execute": _telegram_notify,
        },
        "adb_command": {
            "description": ("Envia um comando ADB ao celular Android (ex.: "
                            "'shell input keyevent KEYCODE_WAKEUP')."),
            "execute": _adb_command,
        },
    }
    return BaseAgent("iotagent", SYSTEM_PROMPT, tools, cfg)


if __name__ == "__main__":
    from core.config import load_config
    agent = create_agent(load_config())
    print("IoTAgent criado com", len(agent.tools), "ferramentas.")
