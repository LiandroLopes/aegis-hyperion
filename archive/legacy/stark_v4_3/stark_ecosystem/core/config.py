"""
Configuração central do ecossistema STARK.
Todas as chaves de API, preferências de voz e integrações opcionais
são gerenciadas por aqui. Valores podem ser editados diretamente ou
configurados na primeira execução via menu interativo.
"""

import json
import os
import sys

# --- Suporte a arquivo .env ---
# Carrega variáveis do .env (pasta do projeto) para usar em vez do JSON:
#   DEEPSEEK_API_KEY, OPENAI_API_KEY, GROQ_API_KEY, GEMINI_API_KEY,
#   OPENROUTER_API_KEY, CUSTOM_API_KEY, CUSTOM_BASE_URL, CUSTOM_MODEL,
#   HOME_ASSISTANT_TOKEN, TELEGRAM_BOT_TOKEN
try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(BASE_DIR, ".env"))
except ImportError:
    pass  # python-dotenv opcional — funciona sem ela

# ---------------------------------------------------------------------------
# Caminhos
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_FILE = os.path.join(BASE_DIR, "stark_config.json")

# ---------------------------------------------------------------------------
# Configuração padrão
# ---------------------------------------------------------------------------
DEFAULT_CONFIG = {
    # --- Provedor de IA ---
    # Opções: "deepseek" (online) | "ollama" (offline/local)
    #         "openai" | "groq" | "gemini" | "anthropic_compat" (atalhos)
    #         "custom" (qualquer API OpenAI-compatível — define base_url/model/chave abaixo)
    "llm_provider": "deepseek",

    # Provedor customizado ("custom")
    "custom_base_url": "",
    "custom_api_key": "",
    "custom_model": "",

    # DeepSeek
    "deepseek_api_key": "",
    "deepseek_base_url": "https://api.deepseek.com",
    "deepseek_model": "deepseek-chat",

    # Ollama
    "ollama_base_url": "http://localhost:11434",
    "ollama_model": "qwen2.5:7b",

    # --- Voz (TTS) ---
    "use_voice": True,
    "voice_speed": 165,          # palavras por minuto
    # Engines de voz:
    #   "auto"   — tenta edge-tts neural (grátis) e recai para o SAPI/espeak
    #   "edge"   — força edge-tts (pt-BR-AntonioNeural / pt-BR-FranciscaNeural)
    #   "sapi"   — força o SAPI nativo do Windows (várias vozes masculinas/femininas)
    #   "custom" — voz externa via API (OpenAI/ElevenLabs — formato /audio/speech)
    "tts_engine": "auto",
    "edge_tts_voice": "pt-BR-AntonioNeural",
    "tts_custom_url": "",
    "tts_custom_api_key": "",
    "tts_custom_voice": "alloy",
    "tts_custom_model": "tts-1",

    # --- Terminal dos agentes ---
    "shell": "cmd",              # "cmd" ou "powershell" (Windows)
    "working_directory": "",     # vazio = pasta do projeto / atual

    # --- Git ---
    "git_commit": True,          # commits semânticos automáticos

    # --- Monitoramento ---
    "hardware_monitor": True,    # monitora CPU/RAM durante tarefas pesadas

    # --- IoT e celular (opcionais) ---
    "iot": {
        "enabled": False,
        "home_assistant_url": "http://homeassistant.local:8123",
        "home_assistant_token": "",
        "telegram_bot_token": "",   # para notificações no celular via Telegram
        "telegram_chat_id": "",
        "adb_device": "",           # dispositivo Android via ADB, ex: 192.168.1.50:5555
    },

    # --- Segurança ---
    "create_backup": True,        # cópia em .backup antes de deletar/renomear

    # --- Comportamento ---
    "language": "pt-BR",
    "max_agent_rounds": 10,

    # Function calling nativo (OpenAI Tools Schema) — true tenta primeiro o
    # modo nativo e, se o provedor não suportar, cai no parsing JSON por prompt
    "use_native_tools": True,

    # Human-in-the-loop — exige confirmação do usuário para ações sensíveis
    # (exclusões, varreduras externas, comandos destrutivos)
    "hitl": True,
}


# Mapa: variável de ambiente (.env) -> campo do config
ENV_MAP = {
    "DEEPSEEK_API_KEY": "deepseek_api_key",
    "OPENAI_API_KEY": "openai_api_key",
    "GROQ_API_KEY": "groq_api_key",
    "GEMINI_API_KEY": "gemini_api_key",
    "OPENROUTER_API_KEY": "openrouter_api_key",
    "CUSTOM_API_KEY": "custom_api_key",
    "CUSTOM_BASE_URL": "custom_base_url",
    "CUSTOM_MODEL": "custom_model",
    "HOME_ASSISTANT_TOKEN": ("iot", "home_assistant_token"),
    "TELEGRAM_BOT_TOKEN": ("iot", "telegram_bot_token"),
    # Voz neural externa (edge-tts grátis ou API TTS OpenAI-compatible)
    "TTS_ENGINE": "tts_engine",
    "TTS_CUSTOM_URL": "tts_custom_url",
    "TTS_CUSTOM_API_KEY": "tts_custom_api_key",
    "TTS_CUSTOM_VOICE": "tts_custom_voice",
    "TTS_CUSTOM_MODEL": "tts_custom_model",
    "EDGE_TTS_VOICE": "edge_tts_voice",
}


def _apply_env_overrides(cfg: dict) -> dict:
    """Sobrepõe campos do config com variáveis do .env / ambiente."""
    for env_var, field in ENV_MAP.items():
        value = os.environ.get(env_var, "").strip()
        if not value:
            continue
        if isinstance(field, tuple):
            section, key = field
            cfg.setdefault(section, {})[key] = value
        else:
            cfg[field] = value
    return cfg


def load_config() -> dict:
    """Carrega a configuração do arquivo (ou cria com os padrões).

    Se existir um arquivo ``.env`` na pasta do projeto, os valores lá definidos
    sobrepõem os do JSON — assim você não expõe chaves sensíveis no config."""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            user_cfg = json.load(f)
        # Mescla com os padrões para não perder chaves novas
        cfg = dict(DEFAULT_CONFIG)
        cfg.update(user_cfg)
        return _apply_env_overrides(cfg)
    # Primeira execução: grava o arquivo padrão
    save_config(DEFAULT_CONFIG)
    cfg = dict(DEFAULT_CONFIG)
    return _apply_env_overrides(cfg)


def save_config(cfg: dict) -> None:
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)


# Atalhos de provedores conhecidos (URL + chave configurável)
PROVIDERS = {
    "deepseek": {
        "base_url": "https://api.deepseek.com",
        "model_key": "deepseek_model",
        "key_key": "deepseek_api_key",
        "default_model": "deepseek-chat",
    },
    "openai": {
        "base_url": "https://api.openai.com/v1",
        "model_key": "openai_model",
        "key_key": "openai_api_key",
        "default_model": "gpt-4o-mini",
    },
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "model_key": "groq_model",
        "key_key": "groq_api_key",
        "default_model": "llama-3.3-70b-versatile",
    },
    "gemini": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "model_key": "gemini_model",
        "key_key": "gemini_api_key",
        "default_model": "gemini-2.0-flash",
    },
    "openrouter": {
        "base_url": "https://openrouter.ai/api/v1",
        "model_key": "openrouter_model",
        "key_key": "openrouter_api_key",
        "default_model": "openai/gpt-4o-mini",
    },
    "ollama": {
        "base_url": "http://localhost:11434/v1",
        "model_key": "ollama_model",
        "key_key": None,  # Ollama não usa chave real
        "default_model": "qwen2.5:7b",
    },
}


def get_api_settings(cfg: dict) -> dict:
    """Retorna endpoint/modelo/chave conforme o provedor escolhido."""
    provider = cfg.get("llm_provider", "deepseek")

    if provider == "custom":
        # Qualquer API OpenAI-compatível — o usuário define tudo
        return {
            "base_url": cfg.get("custom_base_url", ""),
            "model": cfg.get("custom_model", ""),
            "api_key": cfg.get("custom_api_key", ""),
        }

    if provider == "ollama":
        # Ollama funciona sem chave (usa "ollama" como placeholder)
        return {
            "base_url": cfg.get("ollama_base_url", "http://localhost:11434/v1"),
            "model": cfg.get("ollama_model", "qwen2.5:7b"),
            "api_key": "ollama",
        }

    # Provedor conhecido (deepseek, openai, groq, gemini, openrouter...)
    spec = PROVIDERS.get(provider)
    if spec is None:
        # Tenta tratar como URL completa de um provedor arbitrário
        if provider.startswith("http"):
            return {
                "base_url": provider,
                "model": cfg.get("custom_model", ""),
                "api_key": cfg.get("custom_api_key", ""),
            }
        raise ValueError(f"Provedor desconhecido: {provider}. Use um dos atalhos "
                         f"{list(PROVIDERS.keys())}, 'custom' ou uma URL completa.")

    key_field = spec["key_key"]
    api_key = cfg.get(key_field, "") if key_field else "ollama"

    # URL base: prefere a configurada no provedor específico (ex: deepseek_base_url);
    # se vazia, usa a padrão do atalho — assim o usuário pode apontar para um
    # endpoint customizado mesmo com um provedor conhecido
    base_url = cfg.get(f"{provider}_base_url") or spec["base_url"]

    return {
        "base_url": base_url,
        "model": cfg.get(spec["model_key"], spec["default_model"]),
        "api_key": api_key,
    }


if __name__ == "__main__":
    c = load_config()
    print(json.dumps(c, ensure_ascii=False, indent=2))
