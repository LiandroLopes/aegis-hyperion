"""
AEGIS Hyperion — Code Reviewer
Revisão de código linha a linha, auditoria de padrões SOLID e geração de REVIEW.md.
"""

from typing import Any, Dict, Optional
from core.agent_base import BaseAgent
from tools.system_tools import read_file, write_file, list_files

class CodeReviewer(BaseAgent):
    def __init__(self, cfg: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="CodeReviewer",
            role="Auditor de Padrões e Qualidade de Código",
            system_prompt="""Você é o CodeReviewer do A.E.G.I.S. Hyperion.
Analise a base de código gerada, meça legibilidade, complexidade ciclomática e aderência a padrões arquiteturais.
Gere um relatório estruturado `REVIEW.md` com notas e recomendações de melhoria.""",
            cfg=cfg
        )
        self.register_tool("read_file", "Lê código para revisão", {"type": "object", "properties": {"file_path": {"type": "string"}}, "required": ["file_path"]}, read_file)
        self.register_tool("write_file", "Grava o relatório REVIEW.md", {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}, write_file)
