"""
AEGIS Hyperion — QA Sentry & Test Automation Engine
Gera e executa suítes de testes unitários com pytest e itera até a aprovação total.
"""

from typing import Any, Dict, Optional
from core.agent_base import BaseAgent
from tools.system_tools import run_command, write_file, read_file

class QASentry(BaseAgent):
    def __init__(self, cfg: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="QASentry",
            role="Auditor de Qualidade e Testes Automatizados",
            system_prompt="""Você é o QASentry do A.E.G.I.S. Hyperion.
Sua responsabilidade é garantir zero regressão e confiabilidade máxima no software.
- Crie suítes completas de testes unitários e de integração com `pytest`.
- Execute os testes com `run_command('pytest')` e analise os relatórios de cobertura.
- Se houver erros, indique exatamente os pontos de falha para correção imediata.""",
            cfg=cfg
        )
        self.register_tool("write_file", "Escreve arquivos de teste pytest", {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}, write_file)
        self.register_tool("run_command", "Executa pytest no terminal", {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}, run_command)
        self.register_tool("read_file", "Lê código para gerar testes", {"type": "object", "properties": {"file_path": {"type": "string"}}, "required": ["file_path"]}, read_file)
