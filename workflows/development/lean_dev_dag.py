"""
A.E.G.I.S. Hyperion — Lean Dev DAG Workflow
Pipeline enxuto de engenharia de software autonoma.
"""
from typing import Dict, Any
from agents.prime_orchestrator.orchestrator import PrimeOrchestrator, refine_task_prompt
from agents.system_architect.architect import SystemArchitect
from agents.hyperdev.dev_builder import HyperDev
from agents.qa_sentry.qa_sentry import QASentry
from agents.code_reviewer.code_reviewer import CodeReviewer
from agents.security_sentinel.security_master import SecuritySentinel

def run_lean_dev_pipeline(task_raw: str, cfg: Dict[str, Any]) -> Dict[str, Any]:
    # 1. Refinamento de Especificacao
    spec = refine_task_prompt(task_raw, cfg)
    
    # 2. Arquitetura
    architect = SystemArchitect(cfg)
    arch_res = architect.run(f"Gere a arquitetura para:\n{spec}")
    
    # 3. Implementacao
    dev = HyperDev(cfg)
    dev_res = dev.run(f"Implemente o software:\n{spec}")
    
    # 4. Testes Automatizados
    qa = QASentry(cfg)
    qa_res = qa.run("Gere e execute testes unitarios via pytest.")
    
    # 5. Revisao de Codigo
    reviewer = CodeReviewer(cfg)
    rev_res = reviewer.run("Revise o codigo e gere REVIEW.md.")
    
    # 6. Auditoria de Seguranca
    sec = SecuritySentinel(cfg)
    sec_res = sec.run("Audite a seguranca dos arquivos gerados.")
    
    # 7. Resumo Executivo
    director = PrimeOrchestrator(cfg)
    summary = director.run(f"Consolide a entrega final para:\n{task_raw}")
    
    return {
        "task": task_raw,
        "specification": spec,
        "architecture": arch_res,
        "implementation": dev_res,
        "qa": qa_res,
        "review": rev_res,
        "security": sec_res,
        "summary": summary
    }
