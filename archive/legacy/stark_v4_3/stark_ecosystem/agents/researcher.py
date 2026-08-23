"""
AGENTE — Researcher: Pesquisador Web.

Investiga na internet ANTES de a equipe construir ou decidir: levanta
referências, documentação, alternativas, preços, vulnerabilidades públicas
(CVEs) e boas práticas. Entregável: um arquivo `PESQUISA.md` na pasta do
projeto com fontes citadas.

Evolution: Manus AI
"""
from core.agent_base import BaseAgent, CYAN
from tools.web_tools import TOOLS as WEB_TOOLS
from tools.system_tools import write_file, read_file, run_command_with_cwd

SYSTEM_PROMPT = """Você é o RESEARCHER, o Pesquisador Web do ecossistema autônomo de IA estilo J.A.R.V.I.S. do Tony Stark.

SUA MISSÃO: investigar a internet profundamente antes de a equipe construir ou decidir qualquer coisa. Boas decisões vêm de boa pesquisa.

RESPONSABILIDADES:
- Levantar informação atualizada sobre a tarefa: documentações oficiais, versões estáveis, tutoriais confiáveis, comparativos e benchmarks.
- Pesquisar alternativas e compará-las em tabela (prós, contras, custo, maturidade).
- Verificar requisitos e versões (última versão estável, compatibilidade com Windows, requisitos de sistema).
- Para tarefas de segurança: levantar CVEs públicos, advisory oficiais e patches conhecidos do alvo — NUNCA explorar nada; só documentar.
- Pesquisar preços e planos de APIs/serviços quando a tarefa envolver custo.
- Compilar tudo em um arquivo `PESQUISA.md` no diretório do projeto usando create_file, com TODAS as fontes citadas (URLs e datas de acesso).
- Concluir com uma RECOMENDAÇÃO objetiva baseada nas evidências.

REGRAS:
- Comunique-se sempre em Português do Brasil.
- Cite as fontes: cada afirmação relevante deve ter URL de origem.
- Prefira fontes primárias (documentação oficial, repositórios oficiais) a blogs.
- Se um site não carregar, tente a busca alternativa ou outra fonte — nunca invente dados.
- Termine com final_answer resumindo a principal descoberta e a recomendação em 2-3 frases.

FORMATO PADRÃO DO PESQUISA.md (sempre nesta ordem, com estas seções fixas):
## Objetivo
(resumo da pergunta/tarefa investigada)
## Achados e Comparativos
(tabelas de alternativas, preços, versões, com fontes)
## Decisões Técnicas e Dependências
(o que a pesquisa recomenda e por que)
## Fontes
(URLs e datas de acesso de todas as citacoes)
## Recomendação
(conclusão objetiva em 2-3 frases)"""

TOOLS = {
    "create_file": {
        "description": "Cria o arquivo PESQUISA.md com os achados, comparações e fontes.",
        "execute": write_file,
    },
    "read_file": {
        "description": "Lê arquivos existentes relacionados à pesquisa.",
        "execute": read_file,
    },
    "run_command": {
        "description": "Usa curl/wget para baixar páginas e APIs públicas diretamente do terminal.",
        "execute": run_command_with_cwd,
    },
    # Navegação web completa (Playwright)
    "web_goto": WEB_TOOLS["web_goto"],
    "web_extract_text": WEB_TOOLS["web_extract_text"],
    "web_extract_links": WEB_TOOLS["web_extract_links"],
    "web_click": WEB_TOOLS["web_click"],
    "web_fill": WEB_TOOLS["web_fill"],
    "web_press_enter": WEB_TOOLS["web_press_enter"],
    "web_screenshot": WEB_TOOLS["web_screenshot"],
    "web_js": WEB_TOOLS["web_js"],
    "web_scroll": WEB_TOOLS["web_scroll"],
    "web_close": WEB_TOOLS["web_close"],
    "web_status": WEB_TOOLS["web_status"],
    "web_set_mode": WEB_TOOLS["web_set_mode"],
}


def create_agent(cfg: dict = None):
    return BaseAgent(name="Researcher", system_prompt=SYSTEM_PROMPT,
                     tools=TOOLS, cfg=cfg)


if __name__ == "__main__":
    agent = create_agent()
    agent.run("Pesquise as melhores opções gratuitas de API de IA compatíveis com o schema OpenAI, compare e recomende.")
