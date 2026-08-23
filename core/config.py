"""
AEGIS Hyperion — Configuration Engine
Gerenciador unificado de configurações com suporte a variáveis de ambiente (.env),
detecção inteligente de provedores e validação de parâmetros.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict

# Tenta carregar dotenv se disponível
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

CONFIG_FILE = "aegis_config.json"

DEFAULT_CONFIG: Dict[str, Any] = {
    "version": "5.0-hyperion",
    "system_name": "A.E.G.I.S. Hyperion",
    "llm_provider": "deepseek",  # deepseek, groq, openai, gemini, openrouter, ollama, custom
    "api_key": "",
    "custom_base_url": "",
    "custom_model": "",
    "hitl_enabled": True,
    "max_context_turns": 40,
    "use_voice": True,
    "tts_engine": "auto",  # auto, edge, sapi, custom
    "edge_tts_voice": "pt-BR-AntonioNeural",
    "web_port": 8000,
    "web_host": "0.0.0.0",
    "memory_db_path": ".aegis_memory.db",
    "workspace_dir": "workspace",
    "auto_refine_prompts": True,
    "pipeline_profile": "lean_dev" # lean_dev, full_cycle, research_only, security_audit
}

PROVIDER_DEFAULTS = {
    "deepseek": {
        "base_url": "https://api.deepseek.com",
        "model": "deepseek-chat"
    },
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "model": "llama-3.3-70b-versatile"
    },
    "openai": {
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o"
    },
    "openrouter": {
        "base_url": "https://openrouter.ai/api/v1",
        "model": "meta-llama/llama-3.3-70b-instruct"
    },
    "gemini": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "model": "gemini-2.0-flash"
    },
    "ollama": {
        "base_url": "http://localhost:11434/v1",
        "model": "llama3.1"
    },
    "lmstudio": {
        "base_url": "http://localhost:1234/v1",
        "model": "local-model"
    }
}

def load_config() -> Dict[str, Any]:
    cfg = DEFAULT_CONFIG.copy()
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
                cfg.update(saved)
        except Exception:
            pass
    
    # Overrides via ENV
    if os.getenv("AEGIS_LLM_PROVIDER"):
        cfg["llm_provider"] = os.getenv("AEGIS_LLM_PROVIDER")
    if os.getenv("AEGIS_API_KEY"):
        cfg["api_key"] = os.getenv("AEGIS_API_KEY")
    elif os.getenv("DEEPSEEK_API_KEY") and cfg["llm_provider"] == "deepseek":
        cfg["api_key"] = os.getenv("DEEPSEEK_API_KEY")
    elif os.getenv("OPENAI_API_KEY") and cfg["llm_provider"] == "openai":
        cfg["api_key"] = os.getenv("OPENAI_API_KEY")
    elif os.getenv("GROQ_API_KEY") and cfg["llm_provider"] == "groq":
        cfg["api_key"] = os.getenv("GROQ_API_KEY")
        
    return cfg

def save_config(cfg: Dict[str, Any]) -> None:
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)

def get_llm_settings(cfg: Dict[str, Any]) -> Dict[str, str]:
    provider = (cfg.get("llm_provider") or "deepseek").lower()
    key = cfg.get("api_key") or "ollama"
    
    if provider == "custom":
        return {
            "base_url": cfg.get("custom_base_url", "http://localhost:8000/v1"),
            "api_key": key,
            "model": cfg.get("custom_model", "default-model")
        }
    
    defaults = PROVIDER_DEFAULTS.get(provider, PROVIDER_DEFAULTS["deepseek"])
    return {
        "base_url": defaults["base_url"],
        "api_key": key,
        "model": defaults["model"]
    }
