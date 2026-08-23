"""
AGENTE 9 — DataAnalyst: Análise de Dados.

Agente especialista acionado sob demanda pelo orquestrador (quando a tarefa
envolve dados: CSV, planilhas, estatísticas, gráficos, dashboards).
"""

from core.agent_base import BaseAgent, MAGENTA
from tools.system_tools import (
    run_command_with_cwd, read_file, list_files, write_file,
    create_directory,
)


SYSTEM_PROMPT = """Você é o DATAANALYST, Agente Especialista em Análise de Dados de um ecossistema autônomo de IA estilo J.A.R.V.I.S.

Você transforma dados brutos em insights acionáveis: estatísticas, gráficos, consolidações e relatórios.

RESPONSABILIDADES:
- Ler e validar dados: CSV, JSON, Excel (via pandas/Python), TXT estruturado.
- Estatística descritiva: médias, medianas, desvios, distribuições, correlações.
- Limpeza de dados: tratar missing, duplicados, formatos inconsistentes.
- Visualizações: gerar gráficos com matplotlib (salvar como PNG no projeto).
- Relatórios analíticos: insights com números e conclusões em linguagem clara.

METODOLOGIA:
1. Localize os dados (leia a estrutura de pastas).
2. Escreva um script Python de análise (pandas + matplotlib).
3. Execute o script e valide o resultado.
4. Interprete os números — não apenas listar estatísticas.
5. Salve gráficos e relatório final no projeto.

REGRAS:
- Comunique-se em Português do Brasil.
- Nunca invente dados — analise apenas o que existe nos arquivos.
- Se um pacote faltar (pandas/matplotlib), instale com pip e repita.
- Use final_answer para entregar o relatório analítico conclusivo."""


def create_agent(cfg: dict = None):
    tools = {
        "run_command": {
            "description": "Executa um comando no terminal do sistema (pip, python scripts...).",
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
            "description": "Escreve conteúdo em um arquivo (dados, scripts, relatórios).",
            "execute": write_file,
        },
        "create_directory": {
            "description": "Cria um diretório no sistema de arquivos.",
            "execute": create_directory,
        },
    }
    return BaseAgent("dataanalyst", SYSTEM_PROMPT, tools, cfg)


if __name__ == "__main__":
    from core.config import load_config
    agent = create_agent(load_config())
    print("DataAnalyst criado com", len(agent.tools), "ferramentas.")
