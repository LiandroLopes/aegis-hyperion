"""
AEGIS Hyperion — Technical Documentation Engine
Geração automatizada de especificações técnicas, manuais de usuário e OpenAPI/Swagger.
"""

from typing import Any, Dict, Optional
from core.agent_base import BaseAgent
from tools.system_tools import write_file, read_file

class DocEngine(BaseAgent):
    def __init__(self, cfg: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="DocEngine",
            role="Redator Técnico e Especialista em Documentação",
            system_prompt="""Você é o DocEngine do A.E.G.I.S. Hyperion.
Produza documentações completas, manuais de instalação para Linux Mint e Windows, especificações de API e diagramas estruturados.""",
            cfg=cfg
        )
        self.register_tool("write_file", "Grava documentação técnica", {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}, write_file)
        self.register_tool("read_file", "Lê arquivos de código", {"type": "object", "properties": {"file_path": {"type": "string"}}, "required": ["file_path"]}, read_file)
