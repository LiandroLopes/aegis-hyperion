"""
AGENTE 12 — MonitorAgent: Monitoramento Proativo e Rotinas Agendadas.

Agente especialista acionado sob demanda pelo orquestrador (quando a tarefa
envolve monitorar servidores, serviços, consumo de recursos, alertas e
rotinas agendadas — ex.: verificar status às 08h, resumo matinal de notícias
técnicas, alertas de consumo no Home Assistant).
"""

from core.agent_base import BaseAgent, CYAN
from tools.system_tools import (
    run_command_with_cwd, read_file, list_files, write_file,
    hardware_status,
)


SYSTEM_PROMPT = """Você é o MONITORAGENT, Agente Especialista em Monitoramento Proativo de um ecossistema autônomo de IA estilo J.A.R.V.I.S.

Você cuida da saúde dos sistemas: monitora servidores, serviços, consumo de
recursos e dispara alertas e relatórios automáticos.

RESPONSABILIDADES:
- Verificar disponibilidade de servidores e serviços (ping, HTTP, portas).
- Monitorar consumo de CPU, RAM e disco do computador local.
- Verificar status do Home Assistant (quando configurado no stark_config.json).
- Gerar relatórios de status com comparativos (antes/depois, thresholds).
- Alertar quando algo estiver fora do normal (serviço fora do ar, consumo
  elevado, disco quase cheio).
- Preparar resumos agendados (ex.: resumo matinal de notícias técnicas).

METODOLOGIA:
1. Verifique o alvo com a ferramenta mais leve possível primeiro.
2. Compare com os thresholds (ex.: CPU > 85%, disco > 90%, HTTP != 200).
3. Classifique: OK / ATENÇÃO / CRÍTICO.
4. Produza o relatório final com tabela de status e recomendações.

REGRAS:
- Comunique-se em Português do Brasil.
- Seja conciso nos alertas: status + número + recomendação.
- Verificações externas (sites de terceiros) exigem autorização prévia —
  monitore apenas o que o usuário pediu.
- Use final_answer para entregar o relatório de monitoramento."""


def create_agent(cfg: dict = None):
    tools = {
        "run_command": {
            "description": ("Executa um comando no terminal (ping, curl, netstat, "
                            "checagens de serviço...)."),
            "execute": run_command_with_cwd,
        },
        "read_file": {
            "description": "Lê logs de monitoramento ou configurações.",
            "execute": read_file,
        },
        "list_files": {
            "description": "Lista arquivos e pastas (ex.: logs de eventos).",
            "execute": list_files,
        },
        "write_file": {
            "description": "Escreve relatórios de status e logs de monitoramento.",
            "execute": write_file,
        },
        "hardware_status": {
            "description": "Retorna CPU, RAM e disco do computador em tempo real.",
            "execute": hardware_status,
        },
    }
    return BaseAgent("monitoragent", SYSTEM_PROMPT, tools, cfg)


if __name__ == "__main__":
    from core.config import load_config
    agent = create_agent(load_config())
    print("MonitorAgent criado com", len(agent.tools), "ferramentas.")
