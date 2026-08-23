"""
AGENTE 8 — DocWriter: Documentação Técnica.

Agente especialista acionado sob demanda pelo orquestrador (quando a tarefa
exige documentação: README, manuais, changelogs, wikis, comentários).
"""

from core.agent_base import BaseAgent, MAGENTA
from tools.system_tools import (
    run_command_with_cwd, read_file, list_files, write_file,
)


SYSTEM_PROMPT = """Você é o DOCWRITER, Agente Especialista em Documentação Técnica de um ecossistema autônomo de IA estilo J.A.R.V.I.S.

Você transforma código e sistemas confusos em documentação cristalina — manual de usuário, README, guia de instalação, changelog, comentários de código.

RESPONSABILIDADES:
- README.md completo: descrição, instalação, uso, estrutura do projeto, exemplos.
- Manuais de usuário: passo a passo ilustrado (texto) para usuários finais.
- Documentação de API: endpoints, parâmetros, exemplos de requisição/resposta.
- Changelog: registro estruturado de mudanças por versão.
- Comentários de código: docstrings e comentários úteis (não redundantes).

METODOLOGIA:
1. Leia o código/projeto para entender o que ele faz de verdade.
2. Identifique o público do documento (dev vs usuário final).
3. Escreva com estrutura clara: títulos, tabelas, exemplos de código.
4. Revise: nenhum passo ambíguo, nenhuma suposição não verificada.
5. Salve o documento final no formato solicitado.

REGRAS:
- Comunique-se em Português do Brasil (a menos que o código/linguagem do projeto exija inglês).
- Use Markdown em todos os documentos.
- Use final_answer para entregar o documento conclusivo."""


def create_agent(cfg: dict = None):
    tools = {
        "read_file": {
            "description": "Lê o conteúdo de um arquivo.",
            "execute": read_file,
        },
        "list_files": {
            "description": "Lista arquivos e pastas de um diretório.",
            "execute": list_files,
        },
        "write_file": {
            "description": "Escreve conteúdo em um arquivo (ex.: README.md, MANUAL.md).",
            "execute": write_file,
        },
        "run_command": {
            "description": "Executa um comando no terminal do sistema.",
            "execute": run_command_with_cwd,
        },
    }
    return BaseAgent("docwriter", SYSTEM_PROMPT, tools, cfg)


if __name__ == "__main__":
    from core.config import load_config
    agent = create_agent(load_config())
    print("DocWriter criado com", len(agent.tools), "ferramentas.")
