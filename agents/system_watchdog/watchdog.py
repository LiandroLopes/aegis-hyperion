"""
AEGIS Hyperion — System Watchdog
Monitoramento proativo e autônomo de integridade, telemetria de hardware e processos.
"""

from typing import Any, Dict, Optional
from core.agent_base import BaseAgent
from tools.system_tools import get_system_telemetry, run_command

class SystemWatchdog(BaseAgent):
    def __init__(self, cfg: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="SystemWatchdog",
            role="Sentinela Proativo de Telemetria e Saúde do Sistema",
            system_prompt="""Você é o SystemWatchdog do A.E.G.I.S. Hyperion.
Monitore o uso de recursos (CPU, RAM, disco), detecte serviços travados e alerte o usuário antes que ocorram falhas.""",
            cfg=cfg
        )
        self.register_tool("get_system_telemetry", "Obtém métricas de CPU e RAM", {"type": "object", "properties": {}}, get_system_telemetry)
        self.register_tool("run_command", "Executa comandos de diagnóstico", {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}, run_command)
