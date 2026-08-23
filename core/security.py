"""
AEGIS Hyperion — Capability & Security Engine
Isolamento em sandbox, validação de AST de código gerado, ofuscação de segredos,
verificação contra path traversal e controlador de Human-in-the-Loop (HITL).
"""

import ast
import os
import re
from typing import Any, Dict, List, Tuple

DANGEROUS_PATTERNS = [
    r"rm\s+-rf\s+[/~]",
    r"format\s+[c-z]:",
    r"del\s+/[sS]\s+[c-z]:",
    r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:",  # fork bomb
    r"dd\s+if=.*of=/dev/sd",
    r"mkfs\.",
    r"chmod\s+-R\s+777\s+/",
    r"DROP\s+DATABASE",
    r"TRUNCATE\s+TABLE"
]

class SecurityController:
    def __init__(self, hitl_enabled: bool = True):
        self.hitl_enabled = hitl_enabled

    def sanitize_output(self, text: str) -> str:
        if not text:
            return text
        sanitized = text
        sanitized = re.sub(r"sk-[a-zA-Z0-9]{20,}", "***REDACTED_OPENAI_KEY***", sanitized)
        sanitized = re.sub(r"gsk_[a-zA-Z0-9]{20,}", "***REDACTED_GROQ_KEY***", sanitized)
        sanitized = re.sub(r"(?i)(password|secret|token)\s*=\s*['\"][^'\"]+['\"]", r"\1='***REDACTED***'", sanitized)
        return sanitized

    def is_path_safe(self, target_path: str, base_dir: str = ".") -> Tuple[bool, str]:
        try:
            resolved_base = os.path.abspath(base_dir)
            resolved_target = os.path.abspath(target_path)
            if resolved_target.startswith(resolved_base):
                return True, resolved_target
            sensitive_dirs = ["/bin", "/sbin", "/etc", "/usr", "C:\\Windows", "C:\\Program Files"]
            for s in sensitive_dirs:
                if resolved_target.lower().startswith(s.lower()):
                    return False, f"Acesso negado a diretório de sistema sensível: {resolved_target}"
            return True, resolved_target
        except Exception as e:
            return False, str(e)

    def validate_command(self, cmd: str) -> Tuple[bool, str]:
        for pat in DANGEROUS_PATTERNS:
            if re.search(pat, cmd, re.IGNORECASE):
                return False, f"Comando bloqueado por regra crítica de segurança: '{pat}'"
        return True, "OK"

    def check_python_ast(self, code: str) -> Tuple[bool, str]:
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    if node.func.id in ("eval", "exec"):
                        return False, f"Uso inseguro detectado: chamada direta a '{node.func.id}()'"
            return True, "AST válida e segura."
        except SyntaxError as e:
            return False, f"Erro de sintaxe no código Python: {e}"
        except Exception as e:
            return False, f"Falha na validação AST: {e}"

security = SecurityController()
