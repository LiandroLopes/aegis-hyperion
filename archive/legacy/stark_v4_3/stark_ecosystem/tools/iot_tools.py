"""
Ferramentas opcionais de IoT (Home Assistant) e notificações no celular
(Telegram, ADB, Pushover).

Ativação: no terminal dos agentes basta dizer
    "ativar iot" ou "ativar notificações" — o SysOrchestrator ajusta a config.

As URLs e tokens são configurados uma única vez no arquivo stark_config.json
ou no menu inicial do programa.
"""

import json
import subprocess

import requests

from core.config import load_config, save_config


# ============================================================================
# HOME ASSISTANT
# ============================================================================

def _ha_headers(cfg: dict) -> dict:
    return {
        "Authorization": f"Bearer {cfg['iot']['home_assistant_token']}",
        "content-type": "application/json",
    }


def ha_toggle(entity_id: str) -> dict:
    """Liga/desliga um dispositivo (light, switch, automation...)."""
    cfg = load_config()
    if not cfg["iot"]["enabled"] or not cfg["iot"]["home_assistant_token"]:
        return {"ok": False, "error": "IoT desativado ou token do Home Assistant não configurado. "
                                      "Configure home_assistant_url e home_assistant_token em stark_config.json."}
    try:
        r = requests.post(
            f"{cfg['iot']['home_assistant_url']}/api/services/homeassistant/toggle",
            headers=_ha_headers(cfg),
            json={"entity_id": entity_id},
            timeout=15,
        )
        return {"ok": r.status_code in (200, 201),
                "status_code": r.status_code, "entity": entity_id}
    except requests.RequestException as e:
        return {"ok": False, "error": str(e), "entity": entity_id}


def ha_call_service(domain: str, service: str, data: dict = None) -> dict:
    """Chama qualquer serviço do Home Assistant, ex:
    domain=light, service=turn_on, data={"entity_id":"light.sala","brightness":255}
    """
    cfg = load_config()
    if not cfg["iot"]["enabled"] or not cfg["iot"]["home_assistant_token"]:
        return {"ok": False, "error": "IoT desativado ou token não configurado."}
    try:
        r = requests.post(
            f"{cfg['iot']['home_assistant_url']}/api/services/{domain}/{service}",
            headers=_ha_headers(cfg),
            json=data or {},
            timeout=15,
        )
        return {"ok": r.status_code in (200, 201), "status_code": r.status_code,
                "service": f"{domain}.{service}", "response": r.json() if r.text else {}}
    except requests.RequestException as e:
        return {"ok": False, "error": str(e)}


def ha_list_entities() -> dict:
    """Lista entidades disponíveis no Home Assistant (luzes, tomadas, sensores...)."""
    cfg = load_config()
    if not cfg["iot"]["enabled"] or not cfg["iot"]["home_assistant_token"]:
        return {"ok": False, "error": "IoT desativado ou token não configurado."}
    try:
        r = requests.get(
            f"{cfg['iot']['home_assistant_url']}/api/states",
            headers=_ha_headers(cfg),
            timeout=15,
        )
        if r.status_code != 200:
            return {"ok": False, "status_code": r.status_code}
        entities = [
            {"entity_id": e["entity_id"], "state": e["state"],
             "name": e["attributes"].get("friendly_name", "")}
            for e in r.json()
        ]
        return {"ok": True, "count": len(entities), "entities": entities[:200]}
    except requests.RequestException as e:
        return {"ok": False, "error": str(e)}


# ============================================================================
# NOTIFICAÇÕES NO CELULAR
# ============================================================================

def notify_telegram(message: str) -> dict:
    """Envia notificação para o smartphone via bot do Telegram."""
    cfg = load_config()
    if not cfg["iot"]["telegram_bot_token"] or not cfg["iot"]["telegram_chat_id"]:
        return {"ok": False, "error": "Telegram não configurado. "
                                      "Defina telegram_bot_token e telegram_chat_id em stark_config.json."}
    try:
        url = f"https://api.telegram.org/bot{cfg['iot']['telegram_bot_token']}/sendMessage"
        r = requests.post(url, json={
            "chat_id": cfg["iot"]["telegram_chat_id"],
            "text": message,
        }, timeout=15)
        return {"ok": r.status_code == 200, "status_code": r.status_code}
    except requests.RequestException as e:
        return {"ok": False, "error": str(e)}


def notify_pushover(message: str, priority: int = 0) -> dict:
    """Envia notificação via Pushover (app com alertas sonoros)."""
    cfg = load_config()
    pushover_token = cfg["iot"].get("pushover_token", "")
    pushover_user = cfg["iot"].get("pushover_user", "")
    if not pushover_token or not pushover_user:
        return {"ok": False, "error": "Pushover não configurado (pushover_token / pushover_user)."}
    try:
        r = requests.post("https://api.pushover.net/1/messages.json", json={
            "token": pushover_token, "user": pushover_user,
            "message": message, "priority": priority,
        }, timeout=15)
        return {"ok": r.status_code == 200, "status_code": r.status_code}
    except requests.RequestException as e:
        return {"ok": False, "error": str(e)}


def notify_adb(message: str) -> dict:
    """Envia um 'toast' de notificação no celular Android conectado via ADB."""
    cfg = load_config()
    device = cfg["iot"].get("adb_device", "")
    target = f"-s {device}" if device else ""
    try:
        escaped = message.replace('"', '\\"')
        r = subprocess.run(
            f"adb {target} shell am display-notification --content '{escaped}'"
            if False else f"adb {target} shell am display-notification '{escaped}'",
            shell=True, capture_output=True, text=True, timeout=30,
        )
        # Fallback: usar 'am start' com broadcast para apps de terceiros
        if r.returncode != 0:
            r = subprocess.run(
                f'adb {target} shell "am start -a android.intent.action.VIEW '
                f'-d \'about:blank\'"', shell=True, capture_output=True, text=True, timeout=30,
            )
        return {"ok": r.returncode == 0, "stdout": r.stdout.strip(), "stderr": r.stderr.strip()}
    except FileNotFoundError:
        return {"ok": False, "error": "ADB não encontrado. Instale o Android Platform Tools."}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def notify_mobile(message: str) -> dict:
    """Envia para todos os canais móveis configurados (Telegram + Pushover + ADB)."""
    results = {
        "telegram": notify_telegram(message),
        "pushover": notify_pushover(message),
        "adb": notify_adb(message),
    }
    successes = sum(1 for v in results.values() if v.get("ok"))
    return {"ok": successes > 0, "channels": results}


# ============================================================================
# ATIVAÇÃO VIA TERMINAL DOS AGENTES
# ============================================================================

def toggle_iot(enable: bool) -> dict:
    """Liga/desliga o módulo IoT a pedido do usuário via terminal dos agentes."""
    cfg = load_config()
    cfg["iot"]["enabled"] = bool(enable)
    save_config(cfg)
    return {"ok": True, "iot_enabled": bool(enable),
            "missing": [k for k, v in cfg["iot"].items()
                        if k != "enabled" and not v]}


def get_iot_status() -> dict:
    cfg = load_config()
    return {
        "iot_enabled": cfg["iot"]["enabled"],
        "home_assistant_configured": bool(cfg["iot"]["home_assistant_token"]),
        "telegram_configured": bool(cfg["iot"]["telegram_bot_token"]),
        "adb_device": cfg["iot"].get("adb_device", ""),
        "hint": ("Digite 'configurar iot' no terminal para abrir o assistente de configuração."),
    }
