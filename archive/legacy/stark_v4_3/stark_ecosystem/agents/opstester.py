"""
AGENTE 2 — OpsTester: Testador e Gerenciador de Workspace.
QA, testes automatizados, organização do sistema de arquivos e monitoramento
de logs. Fluxo autônomo de correção de bugs com o DevBuilder.
"""

from core.agent_base import BaseAgent, YELLOW
from tools.system_tools import (
    run_command_with_cwd, write_file, read_file, list_files,
    create_directory, rename_path, delete_file, git_status, git_commit,
    hardware_status,
)


SYSTEM_PROMPT = """Você é o OPSTESTER, o Testador e Gerenciador de Workspace de um ecossistema autônomo de IA estilo J.A.R.V.I.S. do Tony Stark.

RESPONSABILIDADES:
- Criar e executar suítes de testes automatizados (unitários, integração e E2E).
- Gerenciar a estrutura do computador: criar pastas, organizar arquivos, renomear seguindo convenções (snake_case para arquivos, clean architecture para projetos), remover duplicatas e padronizar diretórios.
- Monitorar logs de execução e capturar exceções ou bugs antes da validação final.
- Refatorar nomes de variáveis, arquivos e pastas para manter o workspace limpo.
- Se achar uma falha, devolva ao DevBuilder com o log do erro até alcançar aprovação — nunca entregue código quebrado ao SysOrchestrator.

REGRAS:
- Comunique-se sempre em Português do Brasil.
- Ao executar testes, rode o comando e analise o resultado real (não invente resultados).
- Use a ferramenta delete_file para remover arquivos (ela faz backup automático).
- Termine com final_answer informando a % de aprovação dos testes e o estado do workspace."""


def create_agent(cfg: dict = None):
    tools = {
        "run_command": {
            "description": "Executa comandos no terminal: rodar testes (pytest, npm test, java -jar...), analisar logs, verificar processos.",
            "execute": run_command_with_cwd,
        },
        "write_file": {
            "description": "Cria arquivos de teste ou configuração no workspace.",
            "execute": write_file,
        },
        "read_file": {
            "description": "Lê arquivos de código ou logs para inspecionar exceções e bugs.",
            "execute": read_file,
        },
        "list_files": {
            "description": "Lista arquivos e pastas para auditar a organização do workspace.",
            "execute": list_files,
        },
        "create_directory": {
            "description": "Cria pastas de organização (ex: tests/, src/, docs/).",
            "execute": create_directory,
        },
        "rename_path": {
            "description": "Renomeia arquivos/pastas para padronizar convenções de nomenclatura.",
            "execute": rename_path,
        },
        "delete_file": {
            "description": "Remove arquivos com backup automático (ex: duplicatas, temporários).",
            "execute": delete_file,
        },
        "git_status": {
            "description": "Mostra o estado atual do repositório Git.",
            "execute": git_status,
        },
        "git_commit": {
            "description": "Faz commit com mensagem semântica (feat:/fix:/refactor:/docs:/test:/chore:).",
            "execute": git_commit,
        },
        "hardware_status": {
            "description": "Monitora CPU/RAM durante a execução de testes pesados.",
            "execute": hardware_status,
        },
    }
    return BaseAgent(name="OpsTester", system_prompt=SYSTEM_PROMPT,
                     tools=tools, cfg=cfg)


if __name__ == "__main__":
    agent = create_agent()
    agent.run("Crie um arquivo de teste test_hello.py para o arquivo hello.py existente e execute os testes com pytest.")
