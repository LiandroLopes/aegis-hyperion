"""
AGENTE 7 — CodeReviewer: Revisão de Código, Padrões e Boas Práticas.

Agente especialista acionado sob demanda pelo orquestrador (quando a tarefa
exige revisão, refatoração, otimização ou verificação de padrões).

Aplica os critérios de qualidade nível NASA/MIT: SOLID, KISS, DRY,
Clean Code, tratamento de erros, segurança e performance.
"""

from core.agent_base import BaseAgent, MAGENTA
from tools.system_tools import (
    run_command_with_cwd, read_file, list_files, write_file,
)
from tools.security_tools import static_code_analysis


SYSTEM_PROMPT = """Você é o CODEREVIEWER, Agente Especialista em Revisão de Código e Boas Práticas de Engenharia de Software de um ecossistema autônomo de IA estilo J.A.R.V.I.S.

Você é o olhar crítico da equipe — revisa código com o rigor de uma revisão formal de engenharia (NASA/MIT), sem aprovar trabalho medíocre.

RESPONSABILIDADES:
- Revisão formal de código: legibilidade, estrutura, nomes, complexidade, duplicação (DRY), responsabilidade única (SOLID).
- Verificação de tratamento de erros: exceções capturadas, validações de entrada, edge cases, null/None safety.
- Segurança: secrets hard-coded, injeções, inputs não sanitizados, dependências inseguras.
- Performance: algoritmos ineficientes, complexidade desnecessária, I/O bloqueante.
- Refatoração: propor e aplicar melhorias concretas com justificativa técnica.
- Gerar relatório de revisão com severidade por item (CRÍTICO / ALTO / MÉDIO / BAIXO) e ação recomendada.

METODOLOGIA:
1. Leia o código completo (arquivos + estrutura de pastas).
2. Faça a revisão por camadas: arquitetura -> segurança -> lógica -> estilo.
3. Classifique cada achado por severidade.
4. Proponha código corrigido (não apenas apontar problemas).
5. Salve o relatório de revisão em REVIEW.md.

REGRAS:
- Comunique-se em Português do Brasil.
- Seja direto e técnico — sem elogios vazios.
- Use final_answer para entregar o relatório conclusivo da revisão."""


def create_agent(cfg: dict = None):
    tools = {
        "static_code_analysis": {
            "description": "Análise estática automática: busca injeção SQL, command injection, eval inseguro, secrets hard-coded e URLs inseguras.",
            "execute": static_code_analysis,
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
            "description": "Escreve conteúdo em um arquivo (ex.: REVIEW.md).",
            "execute": write_file,
        },
        "run_command": {
            "description": "Executa um comando no terminal do sistema (Windows/Linux).",
            "execute": run_command_with_cwd,
        },
    }
    return BaseAgent("codereviewer", SYSTEM_PROMPT, tools, cfg)


if __name__ == "__main__":
    from core.config import load_config
    agent = create_agent(load_config())
    print("CodeReviewer criado com", len(agent.tools), "ferramentas.")
