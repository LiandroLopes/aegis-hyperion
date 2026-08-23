"""
A.E.G.I.S. Hyperion — Cloud Ops & CI/CD Deployment Workflow
Geração de infraestrutura como código (IaC), Dockerfile e GitHub Actions.
"""
from typing import Dict, Any
from agents.devops_cloud import CloudOpsEngineer

def run_cloud_ops_pipeline(project_name: str, cfg: Dict[str, Any] = None) -> str:
    devops = CloudOpsEngineer(cfg)
    return devops.run(f"Gere Dockerfile multi-stage, docker-compose.yml e workflow de CI/CD para {project_name}.")
