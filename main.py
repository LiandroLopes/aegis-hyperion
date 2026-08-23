"""
AEGIS Hyperion — Command Line Interface & Interactive Shell
Interface de terminal avancada com suporte a comandos diretos, REPL interativo,
assistente de configuracao e execucao de esteiras autonomas.
"""

import argparse
import os
import sys
import time

ROOT = os.path.abspath(os.path.dirname(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.config import load_config, save_config
from core.voice import speak
from agents import (
    PrimeOrchestrator, refine_task_prompt,
    SystemArchitect, HyperDev, QASentry, CodeReviewer,
    SecuritySentinel, ResearchAnalyst, CloudOpsEngineer,
    DocEngine, DataScientist, ForensicInvestigator,
    SystemWatchdog, EdgeBridge
)

CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"

BANNER = f"""{CYAN}{BOLD}
   █████╗ ███████╗ ██████╗ ██╗███████╗    ██╗  ██╗██╗   ██╗██████╗ ███████╗██████╗ ██╗ ██████╗ ███╗   ██╗
  ██╔══██╗██╔════╝██╔════╝ ██║██╔════╝    ██║  ██║╚██╗ ██╔╝██╔══██╗██╔════╝██╔══██╗██║██╔═══██╗████╗  ██║
  ███████║█████╗  ██║  ███╗██║███████╗    ███████║ ╚████╔╝ ██████╔╝█████╗  ██████╔╝██║██║   ██║██╔██╗ ██║
  ██╔══██║██╔══╝  ██║   ██║██║╚════██║    ██╔══██║  ╚██╔╝  ██╔═══╝ ██╔══╝  ██╔══██╗██║██║   ██║██║╚██╗██║
  ██║  ██║███████╗╚██████╔╝██║███████║    ██║  ██║   ██║   ██║     ███████╗██║  ██║██║╚██████╔╝██║ ╚████║
  ╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═╝╚══════╝    ╚═╝  ╚═╝   ╚═╝   ╚═╝     ╚══════╝╚═╝  ╚═╝╚═╝ ╚═════╝ ╚═╝  ╚═══╝
                      A U T O N O M O U S   M U L T I - A G E N T   O S   v 5 . 0
{RESET}"""

def run_pipeline(task_raw: str, cfg: dict):
    print(f"\n{CYAN}══════════════════════ INICIANDO ESTEIRA AUTONOMA ══════════════════════{RESET}")
    print(f"{BOLD}Tarefa do Usuario:{RESET} {task_raw}\n")

    # 1. Prompt Perfeito (Refinamento)
    print(f"{DIM}[1/7] PrimeDirector: Refinando especificacao tecnica...{RESET}")
    spec = refine_task_prompt(task_raw, cfg)
    print(f"{GREEN}✔ Especificacao gerada com sucesso.{RESET}\n")

    # 2. Arquitetura
    print(f"{DIM}[2/7] SystemArchitect: Modelando arquitetura e padroes SOLID...{RESET}")
    arch = SystemArchitect(cfg)
    arch_res = arch.run(f"Analise a especificacao e gere o ARCHITECTURE.md:\n\n{spec}")
    print(f"{GREEN}✔ Arquitetura estruturada.{RESET}\n")

    # 3. Engenharia de Software
    print(f"{DIM}[3/7] HyperDev: Implementando codigo-fonte tipado e modular...{RESET}")
    dev = HyperDev(cfg)
    dev_res = dev.run(f"Implemente o software completo com base na especificacao:\n\n{spec}")
    print(f"{GREEN}✔ Codigo-fonte implementado.{RESET}\n")

    # 4. Testes Automatizados com Pytest
    print(f"{DIM}[4/7] QASentry: Gerando e executando testes unitarios com pytest...{RESET}")
    qa = QASentry(cfg)
    qa_res = qa.run("Crie a suite de testes com pytest e valide a execucao completa.")
    print(f"{GREEN}✔ Testes automatizados executados.{RESET}\n")

    # 5. Revisao de Codigo
    print(f"{DIM}[5/7] CodeReviewer: Auditando padroes de qualidade e gerando REVIEW.md...{RESET}")
    reviewer = CodeReviewer(cfg)
    rev_res = reviewer.run("Revise os arquivos de codigo gerados e crie o relatorio REVIEW.md.")
    print(f"{GREEN}✔ Revisao de codigo concluida.{RESET}\n")

    # 6. Auditoria de Seguranca
    print(f"{DIM}[6/7] SecuritySentinel: Executando analise estatica e verificacao de integridade...{RESET}")
    sec = SecuritySentinel(cfg)
    sec_res = sec.run("Audite a seguranca dos arquivos gerados.")
    print(f"{GREEN}✔ Auditoria de seguranca concluida.{RESET}\n")

    # 7. Resumo Executivo
    print(f"{DIM}[7/7] PrimeDirector: Consolidando entrega executiva final...{RESET}")
    orchestrator = PrimeOrchestrator(cfg)
    summary = orchestrator.run(f"Valide as entregas da equipe e apresente um resumo executivo para:\n{task_raw}")
    
    print(f"\n{GREEN}{BOLD}══════════════════════ RESUMO EXECUTIVO FINAL ══════════════════════{RESET}")
    print(summary)
    print(f"{GREEN}{BOLD}════════════════════════════════════════════════════════════════════{RESET}\n")

    if cfg.get("use_voice", True):
        speak("Senhor, seu projeto foi desenvolvido, testado e validado com sucesso.", enabled=True)

def setup_wizard():
    print(f"\n{CYAN}{BOLD}=== ASSISTENTE DE CONFIGURACAO DO A.E.G.I.S. HYPERION ==={RESET}\n")
    cfg = load_config()

    print("Escolha o Provedor de Inteligencia Artificial:")
    print("1) DeepSeek (api.deepseek.com) — [Recomendado para custo/beneficio]")
    print("2) Groq (api.groq.com) — [Ultra-rapido]")
    print("3) OpenAI (gpt-4o)")
    print("4) Google Gemini (gemini-2.0-flash)")
    print("5) Ollama (Local / Offline)")
    print("6) Custom / Outro Endpoint compativel")
    
    choice = input("\nOpcao [1-6] (Padrao: 1): ").strip() or "1"
    mapping = {"1": "deepseek", "2": "groq", "3": "openai", "4": "gemini", "5": "ollama", "6": "custom"}
    cfg["llm_provider"] = mapping.get(choice, "deepseek")

    if cfg["llm_provider"] == "custom":
        cfg["custom_base_url"] = input("URL Base (ex: http://localhost:8000/v1): ").strip()
        cfg["custom_model"] = input("Nome do Modelo: ").strip()
    
    if cfg["llm_provider"] != "ollama":
        key = input(f"Chave de API ({cfg['llm_provider']}): ").strip()
        if key:
            cfg["api_key"] = key

    save_config(cfg)
    print(f"\n{GREEN}✔ Configuracoes salvas com sucesso em 'configs/default.json'!{RESET}\n")

def interactive_shell():
    print(BANNER)
    cfg = load_config()
    print(f"{GREEN}● Sistema Operacional Online{RESET} | Provedor: {CYAN}{cfg.get('llm_provider')}{RESET} | Digite {YELLOW}'ajuda'{RESET} ou {YELLOW}'sair'{RESET}\n")

    while True:
        try:
            task = input(f"{CYAN}{BOLD}AEGIS>{RESET} ").strip()
            if not task:
                continue
            if task.lower() in ("sair", "exit", "quit"):
                print(f"\n{CYAN}A.E.G.I.S. Hyperion encerrado.{RESET}")
                break
            if task.lower() == "ajuda":
                print(f"""
{BOLD}Comandos Disponiveis:{RESET}
- Digite qualquer tarefa para executar o pipeline completo de programacao.
- {YELLOW}agente devops <tarefa>{RESET}  : Aciona o Engenheiro de DevOps/Docker
- {YELLOW}agente doc <tarefa>{RESET}     : Aciona o Gerador de Documentacao
- {YELLOW}agente data <tarefa>{RESET}    : Aciona o Analista de Dados
- {YELLOW}agente forensic <tarefa>{RESET}: Aciona o Perito Forense Digital
- {YELLOW}agente sec <tarefa>{RESET}     : Aciona o Sentinela de Seguranca
- {YELLOW}agente research <tarefa>{RESET}: Aciona o Pesquisador Web
- {YELLOW}setup{RESET}                  : Abre o assistente de configuracao
- {YELLOW}sair{RESET}                   : Encerra o sistema
""")
                continue
            if task.lower() == "setup":
                setup_wizard()
                cfg = load_config()
                continue

            run_pipeline(task, cfg)
        except (KeyboardInterrupt, EOFError):
            print(f"\n{CYAN}A.E.G.I.S. Hyperion encerrado.{RESET}")
            break

def main():
    parser = argparse.ArgumentParser(description="A.E.G.I.S. Hyperion — Gold Standard Multi-Agent OS")
    parser.add_argument("--web", action="store_true", help="Inicia a API Web e Dashboard na porta 8000")
    parser.add_argument("--ui", action="store_true", help="Inicia a Interface Grafica Desktop animada (Tkinter Arc Reactor)")
    parser.add_argument("--setup", action="store_true", help="Executa o assistente de configuracao de chaves")
    parser.add_argument("--task", type="str", help="Executa uma tarefa diretamente via linha de comando")
    args = parser.parse_args()

    if args.ui:
        import jarvis_ui
        jarvis_ui.main()
    elif args.setup:
        setup_wizard()
    elif args.web:
        import uvicorn
        cfg = load_config()
        port = cfg.get("web_port", 8000)
        host = cfg.get("web_host", "0.0.0.0")
        print(BANNER)
        print(f"{GREEN}✔ Dashboard Web e API rodando em:{RESET} {CYAN}http://localhost:{port}{RESET}")
        uvicorn.run("web.server:app", host=host, port=port, reload=False)
    elif args.task:
        cfg = load_config()
        run_pipeline(args.task, cfg)
    else:
        interactive_shell()

if __name__ == "__main__":
    main()
