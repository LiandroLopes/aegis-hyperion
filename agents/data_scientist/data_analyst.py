"""
AEGIS Hyperion — Data Scientist Agent
Processamento analítico, cálculos estatísticos e relatórios de dados estruturados.
"""

from typing import Any, Dict, Optional
from core.agent_base import BaseAgent
from tools.system_tools import read_file, write_file

class DataScientist(BaseAgent):
    def __init__(self, cfg: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="DataScientist",
            role="Cientista de Dados e Analista Estatístico",
            system_prompt="""Você é o DataScientist do A.E.G.I.S. Hyperion.
Processe arquivos CSV, JSON e bases de dados, calculando métricas analíticas e insights de negócio.""",
            cfg=cfg
        )
        self.register_tool("read_file", "Lê dataset", {"type": "object", "properties": {"file_path": {"type": "string"}}, "required": ["file_path"]}, read_file)
        self.register_tool("write_file", "Grava relatório de dados", {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}, write_file)
