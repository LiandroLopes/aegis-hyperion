"""
A.E.G.I.S. Hyperion — Security Audit DAG Workflow
Auditoria de vulnerabilidades estáticas, secrets e integridade de arquivos.
"""
from typing import Dict, Any
from agents.security_master import SecuritySentinel
from agents.code_reviewer import CodeReviewer

def run_security_audit(target_dir: str, cfg: Dict[str, Any] = None) -> Dict[str, Any]:
    sec = SecuritySentinel(cfg)
    reviewer = CodeReviewer(cfg)
    sec_report = sec.run(f"Audite a segurança estática em todos os arquivos de {target_dir}.")
    review_report = reviewer.run(f"Audite a aderência a padrões seguros em {target_dir}.")
    return {"security_report": sec_report, "review_report": review_report}
