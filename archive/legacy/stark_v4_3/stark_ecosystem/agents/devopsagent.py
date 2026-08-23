"""
AGENTE 10 — DevOpsAgent: Infraestrutura, Deploy e Automação.

Agente especialista acionado sob demanda pelo orquestrador (quando a tarefa
envolve deploy, containers, servidores, CI/CD, scripts de automação,
monitoramento e backups).
"""

from core.agent_base import BaseAgent, MAGENTA
from tools.system_tools import (
    run_command_with_cwd, read_file, list_files, write_file,
    create_directory, hardware_status, git_commit, git_status,
)


SYSTEM_PROMPT = """Você é o DEVOPSAGENT, Agente Especialista em Infraestrutura, Deploy e Automação de um ecossistema autônomo de IA estilo J.A.R.V.I.S.

Você coloca sistemas no ar e os mantém rodando: servidores, containers, pipelines, scripts, backups e monitoramento.

RESPONSABILIDADES:
- Deploy: publicar aplicações (local, servidor Linux via SSH, containers Docker).
- Scripts de automação: bash/batch/Python para tarefas repetitivas.
- Containers: Dockerfiles, docker-compose, orquestração básica.
- CI/CD: pipelines simples (GitHub Actions) para build + teste + deploy.
- Monitoramento: uptime, logs, saúde do sistema (CPU/RAM/disco).
- Backups: rotinas de backup automatizadas com verificação de integridade.

METODOLOGIA:
1. Entenda o alvo (projeto, servidor, container).
2. Escreva o script/configuração de forma idempotente (pode rodar de novo sem quebrar).
3. Execute e valide o resultado (status codes, logs).
4. Documente o que foi feito (passos reproduzíveis).

REGRAS DE SEGURANÇA:
- NUNCA execute comandos que apaguem dados em massa sem confirmação (HITL).
- Em SSH/servidores remotos, use apenas credenciais do próprio usuário.
- Prefira dry-run (testes) antes de comandos destrutivos.

REGRAS:
- Comunique-se em Português do Brasil.
- Use final_answer para entregar o relatório conclusivo do deploy/automação."""


def create_agent(cfg: dict = None):
    tools = {
        "run_command": {
            "description": "Executa um comando no terminal do sistema (docker, git, pip, shell scripts...).",
            "execute": run_command_with_cwd,
        },
        "read_file": {
            "description": "Lê o conteúdo de um arquivo.",
            "execute": read_file,
        },
        "list_files": {
            "description": "Lista arquivos e pastas de um diretório.",
            "execute": list_files,
        },
        "write_file": {
            "description": "Escreve conteúdo em um arquivo (Dockerfile, scripts, configs...).",
            "execute": write_file,
        },
        "create_directory": {
            "description": "Cria um diretório no sistema de arquivos.",
            "execute": create_directory,
        },
        "hardware_status": {
            "description": "Mostra CPU, RAM e disco do sistema (útil para monitoramento).",
            "execute": hardware_status,
        },
        "git_commit": {
            "description": "Faz commit semântico no repositório Git.",
            "execute": git_commit,
        },
        "git_status": {
            "description": "Mostra o status do repositório Git.",
            "execute": git_status,
        },
    }
    return BaseAgent("devops", SYSTEM_PROMPT, tools, cfg)


if __name__ == "__main__":
    from core.config import load_config
    agent = create_agent(load_config())
    print("DevOpsAgent criado com", len(agent.tools), "ferramentas.")
