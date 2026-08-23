"""
AEGIS Hyperion — HyperDev Software Engineer
Implementação de código-fonte de alto desempenho com padrão limpo (Clean Code e SOLID).
"""

from typing import Any, Dict, Optional
from core.agent_base import BaseAgent
from tools.system_tools import write_file, read_file, list_files, run_command

class HyperDev(BaseAgent):
    def __init__(self, cfg: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="HyperDev",
            role="Mestre Engenheiro de Software",
            system_prompt="""Você é o HyperDev do A.E.G.I.S. Hyperion.
Você escreve código-fonte em nível de excelência máxima (NASA/MIT Standard).
- Todo código deve ser modular, tipado (Type Hints), com tratamento de erros robusto.
- Você cria os arquivos necessários usando write_file e testa execuções com run_command.""",
            cfg=cfg
        )
        self.register_tool("write_file", "Escreve arquivo de código", {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}, write_file)
        self.register_tool("read_file", "Lê arquivos existentes", {"type": "object", "properties": {"file_path": {"type": "string"}}, "required": ["file_path"]}, read_file)
        self.register_tool("run_command", "Executa comandos de compilação ou validação", {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}, run_command)
