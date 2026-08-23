"""
AEGIS Hyperion — Security Sentinel
Auditoria estática de segurança (SAST), criptografia e verificação de integridade.
"""

from typing import Any, Dict, Optional
from core.agent_base import BaseAgent
from tools.security_tools import audit_code_security, hash_file, encrypt_data_aes, decrypt_data_aes
from tools.system_tools import read_file, write_file

class SecuritySentinel(BaseAgent):
    def __init__(self, cfg: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="SecuritySentinel",
            role="Especialista em Segurança Cibernética e Criptografia",
            system_prompt="""Você é o SecuritySentinel do A.E.G.I.S. Hyperion.
Audite vulnerabilidades estáticas no código-fonte, valide conformidade com OWASP Top 10,
verifique segredos expostos e aplique hashes SHA-256 e criptografia AES-256 quando solicitado.""",
            cfg=cfg
        )
        self.register_tool("audit_code_security", "Audita vulnerabilidades em código", {"type": "object", "properties": {"code_snippet": {"type": "string"}}, "required": ["code_snippet"]}, audit_code_security)
        self.register_tool("hash_file", "Calcula hash SHA-256 do arquivo", {"type": "object", "properties": {"file_path": {"type": "string"}}, "required": ["file_path"]}, hash_file)
        self.register_tool("read_file", "Lê arquivos para auditoria", {"type": "object", "properties": {"file_path": {"type": "string"}}, "required": ["file_path"]}, read_file)
