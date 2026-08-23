"""
A.E.G.I.S. Hyperion — QA Pytest Loop Workflow
Loop de validação de qualidade e correção contínua de defeitos.
"""
from typing import Dict, Any
from agents.qa_sentry import QASentry
from agents.dev_builder import HyperDev

def run_qa_loop(max_retries: int = 3, cfg: Dict[str, Any] = None) -> bool:
    qa = QASentry(cfg)
    dev = HyperDev(cfg)
    
    for attempt in range(1, max_retries + 1):
        res = qa.run("Execute pytest e verifique se todos os testes passaram.")
        if "FAILED" not in res and "error" not in res.lower():
            return True
        dev.run(f"Corrija as falhas reportadas pelo QASentry no teste:
{res}")
    return False
