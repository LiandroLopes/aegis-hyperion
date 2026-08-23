"""
AEGIS Hyperion — Research Analyst
Inteligência e levantamento web prévio via Playwright / BeautifulSoup.
"""

from typing import Any, Dict, Optional
from core.agent_base import BaseAgent
from tools.web_tools import fetch_web_page
from tools.system_tools import write_file

class ResearchAnalyst(BaseAgent):
    def __init__(self, cfg: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="ResearchAnalyst",
            role="Analista de Inteligência e Pesquisa Web",
            system_prompt="""Você é o ResearchAnalyst do A.E.G.I.S. Hyperion.
Pesquise documentações técnicas, artigos de referência e CVEs na internet, sintetizando descobertas em `RESEARCH.md` com fontes citadas.""",
            cfg=cfg
        )
        self.register_tool("fetch_web_page", "Extrai conteúdo de página web", {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]}, fetch_web_page)
        self.register_tool("write_file", "Grava relatório RESEARCH.md", {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}, write_file)
