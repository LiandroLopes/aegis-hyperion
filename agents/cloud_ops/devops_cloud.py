"""
AEGIS Hyperion — CloudOps Engineer
Containerização (Docker/docker-compose), CI/CD (GitHub Actions), systemd e automação de deploy.
"""

from typing import Any, Dict, Optional
from core.agent_base import BaseAgent
from tools.system_tools import write_file, run_command

class CloudOpsEngineer(BaseAgent):
    def __init__(self, cfg: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="CloudOpsEngineer",
            role="Engenheiro de Infraestrutura, Cloud e CI/CD",
            system_prompt="""Você é o CloudOpsEngineer do A.E.G.I.S. Hyperion.
Você cria configurações profissionais de containerização (Dockerfile multi-stage, docker-compose),
workflows do GitHub Actions para compilação automatizada (incluindo builds de APK e binários) e scripts de serviço systemd.""",
            cfg=cfg
        )
        self.register_tool("write_file", "Grava Dockerfiles e pipelines", {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}, write_file)
        self.register_tool("run_command", "Executa comandos de infra", {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}, run_command)
