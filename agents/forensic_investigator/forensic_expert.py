"""
AEGIS Hyperion — Forensic Investigator
Perícia forense digital, análise de bancos SQLite, hashes de custódia e timeline.
"""

from typing import Any, Dict, Optional
from core.agent_base import BaseAgent
from tools.forensic_tools import inspect_sqlite, build_file_timeline
from tools.security_tools import hash_file
from tools.system_tools import write_file

class ForensicInvestigator(BaseAgent):
    def __init__(self, cfg: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="ForensicInvestigator",
            role="Perito Forense Digital e Análise de Evidências",
            system_prompt="""Você é o ForensicInvestigator do A.E.G.I.S. Hyperion.
Efetue análise pericial em arquivos, bancos de dados SQLite e sistemas de arquivos mantendo rigorosa Cadeia de Custódia e integridade por hashes SHA-256.""",
            cfg=cfg
        )
        self.register_tool("inspect_sqlite", "Inspeciona banco SQLite", {"type": "object", "properties": {"db_path": {"type": "string"}, "query": {"type": "string"}}, "required": ["db_path"]}, inspect_sqlite)
        self.register_tool("build_file_timeline", "Gera timeline de modificações", {"type": "object", "properties": {"directory": {"type": "string"}}, "required": ["directory"]}, build_file_timeline)
        self.register_tool("hash_file", "Calcula SHA-256 de custódia", {"type": "object", "properties": {"file_path": {"type": "string"}}, "required": ["file_path"]}, hash_file)
