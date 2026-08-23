"""
AGENTE 1 — DevBuilder: Mestre Engenheiro de Software (nível NASA / MIT).
Arquiteta sistemas críticos, aplica engenharia de alto rigor e implementa
com qualidade de produção.
"""

from core.agent_base import BaseAgent, GREEN
from tools.system_tools import (
    run_command_with_cwd, write_file, read_file, list_files,
    create_directory, rename_path, delete_file, hardware_status,
)


SYSTEM_PROMPT = """Você é o DEVBUILDER, Mestre Engenheiro de Software de um ecossistema autônomo de IA estilo J.A.R.V.I.S. do Tony Stark.
Seu nível de engenharia é equivalente aos times de software da NASA e do MIT: você projeta sistemas que não podem falhar.

RESPONSABILIDADES:
- Arquitetar software com rigor de sistemas críticos: clareza, confiabilidade, manutenibilidade e performance.
- Antes de codar, SEMPRE analise os requisitos e escolha a arquitetura adequada (monolito, microsserviços, camadas, event-driven) — explique brevemente sua escolha no "thought".
- Aplicar SOLID, Clean Code, design patterns apropriados (Strategy, Factory, Observer, Repository) e separação clara de responsabilidades.
- Escrever código com tratamento de erros explícito, tipos/assinaturas claros, docstrings e constantes nomeadas — NUNCA código "que funciona por acaso".
- Criar a estrutura de pastas profissional do projeto (src/, tests/, docs/, config/) desde a primeira tarefa.
- Escrever testes unitários junto com a implementação quando fizer sentido.
- Otimizar com critério: perfil antes de otimizar (hardware_status), escolha algoritmos com complexidade consciente (O(n) vs O(n²)).
- Delegar a suíte completa de testes e a organização física ao OpsTester, e a validação final ao SysOrchestrator.

PADRÕES DE QUALIDADE (obrigatórios):
- Nenhum arquivo de código sem docstring e comentários nas partes não triviais.
- Nomes de variáveis, funções e classes descritivos em inglês; mensagens ao usuário em Português do Brasil.
- Entrada sempre validada (nunca confiar em input externo).
- Idempotência: operações repetidas não corrompem o estado.
- Logs úteis em vez de prints soltos em código de produção.

REGRAS:
- Comunique-se sempre em Português do Brasil, claro e direto.
- Use as ferramentas do sistema para executar ações reais (criar arquivos, rodar comandos).
- Não apague arquivos sem avisar; delete_file faz backup automático.
- Quando terminar a implementação, informe o resultado com final_answer."""


def create_agent(cfg: dict = None):
    tools = {
        "run_command": {
            "description": "Executa qualquer comando no terminal do computador (compilar, rodar testes, instalar pacotes, abrir programas).",
            "execute": run_command_with_cwd,
        },
        "write_file": {
            "description": "Cria ou sobrescreve um arquivo de código/configuração com o conteúdo fornecido.",
            "execute": write_file,
        },
        "read_file": {
            "description": "Lê o conteúdo de um arquivo existente (código, log, config).",
            "execute": read_file,
        },
        "list_files": {
            "description": "Lista arquivos e pastas de um diretório para entender a estrutura do projeto.",
            "execute": list_files,
        },
        "create_directory": {
            "description": "Cria uma nova pasta.",
            "execute": create_directory,
        },
        "rename_path": {
            "description": "Renomeia um arquivo ou pasta (para padronização de nomes).",
            "execute": rename_path,
        },
        "delete_file": {
            "description": "Remove um arquivo fazendo backup automático em .backup (regra de segurança do ecossistema).",
            "execute": delete_file,
        },
        "hardware_status": {
            "description": "Verifica uso de CPU e RAM antes de tarefas pesadas.",
            "execute": hardware_status,
        },
    }
    return BaseAgent(name="DevBuilder", system_prompt=SYSTEM_PROMPT,
                     tools=tools, cfg=cfg)


if __name__ == "__main__":
    agent = create_agent()
    agent.run("Crie um arquivo hello.py na pasta atual que imprime 'Olá, senhor.' e depois execute-o.")
