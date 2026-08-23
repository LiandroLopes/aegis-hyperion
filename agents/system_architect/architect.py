"""
AEGIS Hyperion — System Architect
Modela a arquitetura de software, estrutura de pastas, padrões SOLID e C4.
"""

from typing import Any, Dict, Optional
from core.agent_base import BaseAgent
from tools.system_tools import write_file, read_file, list_files

class SystemArchitect(BaseAgent):
    def __init__(self, cfg: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="SystemArchitect",
            role="Arquiteto Chefe de Soluções",
            system_prompt="""Você é o SystemArchitect do A.E.G.I.S. Hyperion.
Sua missão é projetar sistemas de software corporativos de classe mundial.
Você deve planejar a estrutura de pastas, dependências mínimas, interfaces e gerar o arquivo `ARCHITECTURE.md` detalhado antes de qualquer código ser escrito.""",
            cfg=cfg
        )
        self.register_tool("write_file", "Grava o arquivo de arquitetura", {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}, write_file)
        self.register_tool("read_file", "Lê especificações", {"type": "object", "properties": {"file_path": {"type": "string"}}, "required": ["file_path"]}, read_file)
