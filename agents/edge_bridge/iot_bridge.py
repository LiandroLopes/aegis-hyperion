"""
AEGIS Hyperion — IoT & Edge Bridge Agent
Integração com automação residencial (Home Assistant) e notificações móveis (Telegram/ADB).
"""

from typing import Any, Dict, Optional
from core.agent_base import BaseAgent
from tools.system_tools import run_command

class EdgeBridge(BaseAgent):
    def __init__(self, cfg: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="EdgeBridge",
            role="Ponte IoT, Automação Residencial e Notificações Móveis",
            system_prompt="""Você é o EdgeBridge do A.E.G.I.S. Hyperion.
Controle dispositivos inteligentes e envie alertas para o celular via Telegram ou webhooks locais.""",
            cfg=cfg
        )
        self.register_tool("run_command", "Executa comandos de rede/ADB", {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}, run_command)
