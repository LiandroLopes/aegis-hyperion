#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════╗
║                S T A R K   E C O S Y S T E M   v4                    ║
║  Ecossistema autônomo de 13 agentes de IA — estilo J.A.R.V.I.S.       ║
║                                                                      ║
║   Researcher .............. Pesquisador Web                          ║
║   Architect ............... Projetista de Soluções                   ║
║   DevBuilder ............. Mestre Engenheiro (nível NASA/MIT)        ║
║   OpsTester .............. Testador e Gerenciador de Workspace       ║
║   SecMaster .............. Segurança, Cripto e Perícia Digital       ║
║   CodeReviewer ........... Revisor de Código e Padrões               ║
║   DocWriter .............. Documentação Técnica                     ║
║   DataAnalyst ............ Análise de Dados                         ║
║   DevOpsAgent ............ Infraestrutura e Deploy                   ║
║   ForensicAnalyzer ....... Perícia Digital e Laudos                  ║
║   MonitorAgent ........... Monitoramento Proativo Agendado           ║
║   IoTAgent ............... Casa Inteligente, Telegram e Celular      ║
║   SysOrchestrator ........ Validador, Orquestrador e Hub de Disp.    ║
╚══════════════════════════════════════════════════════════════════════╝

Uso:
    python main.py                 -> terminal interativo dos agentes
    python main.py setup           -> assistente de configuração inicial
    python main.py voices          -> lista vozes disponíveis
    python main.py test            -> teste rápido do fluxo completo
    python main.py --web           -> API REST + WebSocket (controle remoto)
    python main.py --ui            -> interface visual animada
"""

import sys
import os

# Garante que o projeto está no PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.config import load_config, save_config
from core.agent_base import CYAN, RESET, BOLD, DIM, GREEN, RED, BLUE, YELLOW, MAGENTA
from agents.researcher import create_agent as researcher_agent
from agents.architect import create_agent as architect_agent
from agents.devbuilder import create_agent as devbuilder_agent
from agents.opstester import create_agent as opstester_agent
from agents.secmaster import create_agent as secmaster_agent
from agents.sysorchestrator import create_agent as sysorchestrator_agent
from agents.codereviewer import create_agent as codereviewer_agent
from agents.docwriter import create_agent as docwriter_agent
from agents.dataanalyst import create_agent as dataanalyst_agent
from agents.devopsagent import create_agent as devopsagent_agent
from agents.forensicanalyzer import create_agent as forensicanalyzer_agent
from agents.monitoragent import create_agent as monitoragent_agent
from agents.iotagent import create_agent as iotagent_agent
from core.voice import speak, get_available_voices

# Palavras que acionam Researcher e Architect antes do fluxo de construção
KEYWORDS_RESEARCH = ("pesquis", "levanta", "descubra", "investigue", "compare",
                     "qual o melhor", "qual é a melhor", "verifique na internet")
KEYWORDS_ARCHITECT = ("arquitete", "projete", "desenhe o sistema", "planeje")

# Palavras que ativam o SecMaster sob demanda
KEYWORDS_SEC = ("auditor", "vulnerabil", "pentest", "varredura", "scan",
                "forens", "perícia", "pericia", "criptograf", "hash", "exif",
                "metadado", "invas", "ataque", "seguran", "evasão", "exploit",
                "proteg", "cifrar", "encrypt", "decrypt")

# Palavras que ativam o CodeReviewer sob demanda
KEYWORDS_REVIEW = ("revise o código", "code review", "review do código",
                   "análise estática", "analise estaticamente", "boas práticas",
                   "refatore", "melhore o código", "otimize o código",
                   "revisão de código", "revisao de codigo")

# Palavras que ativam o DocWriter sob demanda
KEYWORDS_DOC = ("documente", "escreva a documentação", "escreva a documentacao",
                "leia-me", "readme", "manual de usuário", "manual do usuario",
                "wiki", "changelog", "comente o código", "documentação técnica",
                "documentacao tecnica")

# Palavras que acionam o DataAnalyst
KEYWORDS_DATA = ("analise os dados", "analise os dados", "dados de", "dataset",
                 "planilha", "csv", "estatístic", "estatistic", "gráfico",
                 "grafico", "dashboard", "extrair dados", "consolidar")

# Palavras que acionam o DevOpsAgent
KEYWORDS_DEVOPS = ("deploy", "deployar", "implante", "implanta", "docker",
                   "container", "ci/cd", "pipeline", "servidor", "linux",
                   "shell script", "bash", "automação de infra", "automacao de infra",
                   "backup", "monitora", "uptime", "ssh", "firewall")

# Palavras que acionam o ForensicAnalyzer (perícia digital dedicada)
KEYWORDS_FORENSIC = ("laudo pericial", "laudo forense", "análise forense",
                     "analise forense", "timeline", "linha do tempo",
                     "evidências", "evidencias", "custódia", "custodia",
                     "sqlite", "histórico de navegação", "historico de navegacao")

# Palavras que acionam o MonitorAgent
KEYWORDS_MONITOR = ("verifique o servidor", "verifique o site", "status do servidor",
                    "relatório de monitoramento", "relatorio de monitoramento",
                    "alerta de consumo", "está no ar", "esta no ar", "uptime check")

# Palavras que acionam o IoTAgent (casa e celular)
KEYWORDS_IOT = ("home assistant", "iot", "aparelho da casa", "dispositivo da casa",
                "telegram", "notificação no celular", "notificacao no celular",
                "adb", "ligue a luz", "desligue a luz", "controle a casa",
                "controle da casa")


Banner = f"""
{BOLD}{CYAN}
╔══════════════════════════════════════════════════════════════════════╗
║                S T A R K   E C O S Y S T E M   v4                    ║
║         Ecossistema autônomo de agentes — estilo J.A.R.V.I.S.        ║
╠══════════════════════════════════════════════════════════════════════╣
║  {YELLOW}[RES]{RESET}{CYAN}  Researcher     Pesquisador Web                    {BOLD}{RESET}  ║
║  {YELLOW}[ARC]{RESET}{CYAN}  Architect      Projetista de Soluções             {BOLD}{RESET}  ║
║  {BLUE}[DEV]{RESET}{CYAN}  DevBuilder     Mestre Engenheiro (nível NASA/MIT){BOLD} {RESET}  ║
║  {BOLD}{RESET}{CYAN}  [OPS]{RESET}{CYAN}  OpsTester      Testador e Gerenciador de Workspace {BOLD}{RESET}  ║
║  {RED}[SEC]{RESET}{CYAN}  SecMaster      Segurança, Cripto e Perícia Digital {BOLD}{RESET}  ║
║  {MAGENTA}[REV]{RESET}{CYAN}  CodeReviewer   Revisão de Código e Padrões       {BOLD}{RESET}  ║
║  {MAGENTA}[DOC]{RESET}{CYAN}  DocWriter      Documentação Técnica              {BOLD}{RESET}  ║
║  {MAGENTA}[DAT]{RESET}{CYAN}  DataAnalyst    Análise de Dados                  {BOLD}{RESET}  ║
║  {MAGENTA}[INF]{RESET}{CYAN}  DevOpsAgent    Infraestrutura e Deploy           {BOLD}{RESET}  ║
║  {BOLD}{RESET}{CYAN}  [SYS]{RESET}{CYAN}  SysOrchestrator  Validador e Hub de Dispositivos  {BOLD}{RESET}  ║
╚══════════════════════════════════════════════════════════════════════╝{RESET}
"""


# ============================================================================
# SETUP INTERATIVO
# ============================================================================

def setup_wizard(cfg: dict):
    """Assistente de configuração na primeira execução."""
    print(f"\n{BOLD}{CYAN}=== Assistente de configuração STARK ==={RESET}\n")

    # 1. Provedor de IA — qualquer API
    print("1) Escolha o cérebro dos agentes (funciona com QUALQUER API):")
    print("   [1] DeepSeek  (online)")
    print("   [2] Ollama    (offline — 100% no seu computador)")
    print("   [3] OpenAI    (online)")
    print("   [4] Groq      (online — ultrarrápido)")
    print("   [5] Gemini    (online)")
    print("   [6] Qualquer outra API (URL customizada)")
    choice = input("   Opção (1-6): ").strip()
    mapping = {
        "1": ("deepseek", "Cole sua DeepSeek API Key: ", "deepseek_api_key"),
        "3": ("openai", "Cole sua OpenAI API Key: ", "openai_api_key"),
        "4": ("groq", "Cole sua Groq API Key: ", "groq_api_key"),
        "5": ("gemini", "Cole sua Gemini API Key (API Key do Google AI Studio): ", "gemini_api_key"),
    }
    if choice == "2":
        cfg["llm_provider"] = "ollama"
        model = input("   Nome do modelo Ollama (padrão: qwen2.5:7b): ").strip()
        cfg["ollama_model"] = model or "qwen2.5:7b"
    elif choice == "6":
        cfg["llm_provider"] = "custom"
        cfg["custom_base_url"] = input("   URL da API (ex: https://api.exemplo.com/v1): ").strip()
        cfg["custom_model"] = input("   Nome do modelo: ").strip()
        cfg["custom_api_key"] = input("   API Key (ou 'ollama' se não precisar): ").strip()
    else:
        provider, question, key_field = mapping.get(choice, mapping["1"])
        cfg["llm_provider"] = provider
        key = input(f"   {question}").strip()
        cfg[key_field] = key

    # 2. Voz
    print("\n2) Usar voz J.A.R.V.I.S.? (s/n, padrão: s)")
    if input("   ").strip().lower().startswith("n"):
        cfg["use_voice"] = False
    else:
        print("   Escolha o motor de voz:")
        print("   [1] Automático — edge-tts neural grátis + fallback para o sistema (padrão)")
        print("   [2] Sistema (SAPI do Windows — suas vozes instaladas, masculinas/femininas)")
        print("   [3] edge-tts neural (pt-BR-AntonioNeural — som de estúdio, grátis)")
        print("   [4] API externa (OpenAI/ElevenLabs — tts_custom_url + chave)")
        voz = input("   ").strip()
        voz_map = {"2": "sapi", "3": "edge", "4": "custom"}
        if voz in voz_map:
            cfg["tts_engine"] = voz_map[voz]
            if voz == "4":
                cfg["tts_custom_url"] = input(
                    "   URL da API (ex.: https://api.openai.com/v1): ").strip()
                cfg["tts_custom_api_key"] = input("   Chave da API TTS: ").strip()
                voice_opt = input(
                    "   Nome da voz (padrão: alloy): ").strip()
                cfg["tts_custom_voice"] = voice_opt or cfg["tts_custom_voice"]
        elif voz == "3":
            vopt = input(
                "   Voz (padrão: pt-BR-AntonioNeural; feminina: pt-BR-FranciscaNeural): ").strip()
            cfg["edge_tts_voice"] = vopt or cfg["edge_tts_voice"]

    # 3. IoT (opcional)
    print("\n3) Configurar IoT / notificações no celular agora? (s/n, padrão: n)")
    if input("   ").strip().lower().startswith("s"):
        cfg["iot"]["enabled"] = True
        ha_url = input("   URL do Home Assistant (padrão: http://homeassistant.local:8123): ").strip()
        cfg["iot"]["home_assistant_url"] = ha_url or cfg["iot"]["home_assistant_url"]
        cfg["iot"]["home_assistant_token"] = input("   Token do Home Assistant: ").strip()
        cfg["iot"]["telegram_bot_token"] = input("   Bot token do Telegram (opcional): ").strip()
        cfg["iot"]["telegram_chat_id"] = input("   Chat ID do Telegram (opcional): ").strip()
    else:
        cfg["iot"]["enabled"] = False

    # 4. Human-in-the-loop
    print("\n4) Human-in-the-loop (confirmar ações sensíveis)? (s/n, padrão: s)")
    if input("   ").strip().lower().startswith("n"):
        cfg["hitl"] = False

    # 5. Function calling nativo
    print("\n5) Usar function calling nativo (OpenAI Tools Schema) se disponível? (s/n, padrão: s)")
    if input("   ").strip().lower().startswith("n"):
        cfg["use_native_tools"] = False

    save_config(cfg)
    print(f"\n{GREEN}Configuração salva em stark_config.json. Execute 'python main.py' para iniciar.{RESET}")


# ============================================================================
# CONFIG VIA TERMINAL DOS AGENTES
# ============================================================================

def handle_agent_command(cmd: str, agents: dict, cfg: dict):
    """Comandos especiais digitados no terminal dos agentes."""
    parts = cmd.strip().split()
    keyword = parts[0].lower() if parts else ""

    if keyword == "sair" or keyword == "exit":
        return "exit"

    if keyword == "ativar":
        alvo = parts[1].lower() if len(parts) > 1 else ""
        if "iot" in alvo:
            agents["sys"].run("Ative o módulo IoT agora usando a ferramenta toggle_iot com enable=true.")
        elif "voz" in alvo or "voice" in alvo:
            cfg["use_voice"] = True
            save_config(cfg)
            speak("Voz ativada, senhor.")
        elif "not" in alvo or "telegram" in alvo:
            agents["sys"].run("Ative as notificações no celular via Telegram com o que estiver configurado.")
        elif "hitl" in alvo:
            cfg["hitl"] = True
            save_config(cfg)
            print(f"{GREEN}[OK]{RESET} Human-in-the-loop ativado.")
        return "done"

    if keyword == "desativar":
        alvo = parts[1].lower() if len(parts) > 1 else ""
        if "iot" in alvo:
            agents["sys"].run("Desative o módulo IoT agora usando a ferramenta toggle_iot com enable=false.")
        elif "voz" in alvo or "voice" in alvo:
            cfg["use_voice"] = False
            save_config(cfg)
            print(f"{CYAN}[SISTEMA]{RESET} Voz desativada.")
        elif "hitl" in alvo:
            cfg["hitl"] = False
            save_config(cfg)
            print(f"{CYAN}[SISTEMA]{RESET} Human-in-the-loop desativado.")
        return "done"

    if keyword == "status":
        agents["sys"].run("Faça um resumo: status do módulo IoT, canais móveis configurados e estado geral.")
        return "done"

    if keyword == "trocar-api" or keyword == "trocar-ia":
        novo = parts[1].strip().lower() if len(parts) > 1 else ""
        validos = ["deepseek", "ollama", "openai", "groq", "gemini", "openrouter", "custom"]
        if novo not in validos:
            print(f"{RED}[ERRO]{RESET} Provedores válidos: {validos}. Ex: trocar-api groq")
        else:
            cfg["llm_provider"] = novo
            save_config(cfg)
            label = "Ollama (offline)" if novo == "ollama" else novo.upper()
            print(f"{GREEN}[OK]{RESET} Cérebro trocado para {label}. Novas tarefas usarão o novo provedor.")
        return "done"

    if keyword == "vozes":
        print(f"\n{CYAN}Vozes disponíveis no sistema:{RESET}")
        for v in get_available_voices():
            print(f"  - {v}")
        return "done"

    if keyword == "auditoria":
        alvo = " ".join(parts[1:]).strip()
        if not alvo:
            print(f"{RED}[ERRO]{RESET} Use: auditoria <arquivo ou pasta>")
            return "done"
        agents["sec"].run(
            f"Faça uma auditoria completa de segurança do alvo: {alvo}. "
            "Use static_code_analysis nos arquivos de código encontrados, "
            "verifique metadados, gere hashes SHA-256 e entregue um relatório técnico.")
        return "done"

    if keyword == "criptografia":
        alvo = " ".join(parts[1:]).strip()
        if not alvo:
            print(f"{RED}[ERRO]{RESET} Use: criptografia <arquivo>")
            return "done"
        agents["sec"].run(
            f"Trabalhe com criptografia do arquivo: {alvo}. "
            "Se terminar em .enc, descriptografe (peça a senha ao usuário antes). "
            "Senão, criptografe com AES-256-CBC (peça a senha ao usuário antes) "
            "e gere o hash SHA-256 do arquivo original e do cifrado.")
        return "done"

    if keyword == "tokens":
        print(f"\n{BOLD}{CYAN}=== Contador de tokens da sessão ==={RESET}")
        total_geral = 0
        for name in ("res", "arc", "dev", "ops", "sec", "sys"):
            ag = agents.get(name)
            if ag:
                linha = ag.token_report()
                print(f"  {linha}")
        # Total geral da sessão
        total = sum(a.llm.token_total for a in agents.values())
        print(f"  {BOLD}TOTAL GERAL: {total:,} tokens{RESET}")
        print()
        return "done"

    if keyword == "navegar":
        from tools.web_tools import set_nav_mode
        modo = " ".join(parts[1:]).strip().lower()
        if "meu" in modo or "real" in modo:
            r = set_nav_mode("user")
        else:
            r = set_nav_mode("isolated")
        if r.get("ok"):
            print(f"{GREEN}[OK]{RESET} {r['message']}")
        else:
            print(f"{RED}[ERRO]{RESET} {r.get('error', 'Falha ao alternar modo de navegação.')}")
        return "done"

    if keyword == "ajuda" or keyword == "help":
        print(f"""
{BOLD}{CYAN}=== Comandos do terminal STARK ==={RESET}
  digite sua tarefa.......... pipeline enxuto: refine → arc → dev → ops → review → sec → sys
  agente <x> <tarefa>........ só o agente <x> roda (sob demanda):
                              res arc dev ops review sec doc data devops forensic monitor iot sys
  pesquisa <tarefa>.......... aciona o Researcher (levantar dados na web)
  arquitetura <tarefa>....... aciona o Architect (projetar a solução)
  auditoria <arquivo/pasta>.. aciona o SecMaster (segurança/forense)
  criptografia <arquivo>..... aciona o SecMaster para cifrar/decifrar
  navegar com meu navegador.. usa seu Chrome real (logins salvos)
  navegar isolado............ volta ao navegador limpo (padrão)
  tokens..................... consumo de tokens por agente e total
  ativar iot / voz / hitl.... liga módulos opcionais
  desativar iot / voz / hitl. desliga módulos
  status..................... resumo do IoT e canais móveis
  trocar-api <provedor>...... troca o cérebro na hora (deepseek/ollama/openai/groq/gemini/custom)
  vozes...................... lista as vozes do sistema
  ajuda...................... mostra esta ajuda
  sair....................... encerra o programa

Fluxo padrão (v4.3) — pipeline enxuto de programação:
  Sys(refine prompt) → Architect → DevBuilder → OpsTester → CodeReviewer → SecMaster → Sys(resumo)
Detecção sob demanda (intenção estrita e exclusiva — não roda no padrão):
- agente research ... / pesquise / descubra / investigue .. Researcher
- agente forensic .. / laudo / timeline / sqlite ......... ForensicAnalyzer
- agente monitor ... / status do servidor / uptime ....... MonitorAgent
- agente iot ....... / home assistant / ligar a luz ...... IoTAgent
- agente devops .... / deploy / docker / ssh ............. DevOpsAgent
- agente doc ....... / documente / readme ................ DocWriter
- agente data ...... / csv / planilha / gráfico .......... DataAnalyst
- auditoria / vulnerabilidade / pentest / perícia /
  criptografia / hash ................................... SecMaster
- o consumo de tokens é exibido a cada rodada de raciocínio
""")
        return "done"

    return None


# ============================================================================
# LOOP PRINCIPAL
# ============================================================================

def run_full_pipeline(agents: dict, task: str):
    """v4.3 — PIPELINE ENXUTO padrão para tarefas de programação:

        0. SysOrchestrator refina o prompt ("Prompt Perfeito")
        1. Architect        → ARQUITETURA.md
        2. DevBuilder       → implementação do código
        3. OpsTester        → testes pytest, loop de correção até aprovar
        4. CodeReviewer     → REVIEW.md (qualidade)
        5. SecMaster        → static_code_analysis + parecer de segurança
        6. SysOrchestrator  → resumo final ao usuário

        Os demais agentes (Researcher, DevOps, DocWriter, DataAnalyst,
        ForensicAnalyzer, MonitorAgent, IoTAgent) NÃO rodam no fluxo padrão:
        são acionados apenas sob demanda — pelo prefixo `agente <x>` no CLI
        ou pelo parâmetro agent= na API web.
    """
    print(f"\n{CYAN}═══ Enviando ao time: {task} ═══{RESET}\n")

    # 0. PROMPT PERFEITO — refinamento automático na entrada (novo v4.3)
    print(f"{DIM}[SysOrchestrator] Refinando o prompt da tarefa...{RESET}")
    try:
        from agents.sysorchestrator import refine_task_prompt
        task_spec = refine_task_prompt(task, cfg=load_config())
        if task_spec != task:
            print(f"{GREEN}[SysOrchestrator] Prompt refinado com sucesso — "
                  f"Objetivo / Requisitos / Entradas e Saídas / "
                  f"Critérios de Aceitação definidos.{RESET}\n")
        else:
            print(f"{DIM}[SysOrchestrator] Usando o pedido original "
                  f"(refinamento dispensado).{RESET}\n")
    except Exception as exc:  # nunca bloqueia: cai no pedido original
        task_spec = task
        print(f"{DIM}[SysOrchestrator] Refinamento indisponível — "
              f"usando pedido original ({exc}).{RESET}\n")

    # 1. Arquitetura — Architect recebe a ESPECIFICAÇÃO REFINADA (novo v4.3)
    print(f"\n{YELLOW}═══ Fase de projeto — Architect acionado ═══{RESET}\n")
    arch_report = agents["arc"].run(task_spec)

    # 2. Desenvolvimento — DevBuilder nível NASA/MIT com a especificação
    build_report = agents["dev"].run(
        f"{task_spec}\n\nArquitetura definida pelo Architect: {arch_report}")

    # 3. Testes e QA — pytest + loop de correção até aprovação (padrão v4.3)
    print(f"\n{YELLOW}═══ Fase de testes — OpsTester acionado ═══{RESET}\n")
    test_report = agents["ops"].run(
        f"{task_spec}\n\n"
        f"Arquitetura: {arch_report}\n\n"
        f"Avalie e teste o trabalho do DevBuilder. "
        f"Relatório dele: {build_report}. "
        "Crie e execute testes automatizados (pytest). Se houver falha, "
        "corrija o código e teste de novo até aprovar."
    )

    # 4. Revisão de código — CodeReviewer gera REVIEW.md (padrão v4.3)
    print(f"\n{YELLOW}═══ Revisão de código — CodeReviewer acionado ═══{RESET}\n")
    review_report = agents["review"].run(
        f"{task_spec}\n\nArquitetura: {arch_report}\n\n"
        f"Revise o trabalho do DevBuilder (qualidade, Clean Code, SOLID) e "
        f"gere o arquivo REVIEW.md. Relatório do Dev: {build_report}")
    print(f"\n{BOLD}{CYAN}═══════ REVISÃO DE CÓDIGO ═══════{RESET}")
    print(review_report)
    print(f"{BOLD}{CYAN}═════════════════════════════{RESET}\n")

    # 5. Segurança — SecMaster executa static_code_analysis e gera parecer (v4.3)
    print(f"\n{YELLOW}═══ Segurança — SecMaster acionado ═══{RESET}\n")
    sec_report = agents["sec"].run(
        f"{task_spec}\n\nArquitetura: {arch_report}\n\n"
        f"Execute static_code_analysis no código produzido, corrija as "
        f"vulnerabilidades encontradas no código do projeto (se houver) e "
        f"gere o parecer de segurança. Relatório do Dev: {build_report}")
    print(f"\n{BOLD}{RED}═══════ RELATÓRIO DE SEGURANÇA ═══════{RESET}")
    print(sec_report)
    print(f"{BOLD}{RED}══════════════════════════════════════{RESET}\n")

    # NOTA v4.3: DocWriter, DevOpsAgent, DataAnalyst, ForensicAnalyzer,
    # MonitorAgent e IoTAgent NÃO fazem parte do fluxo padrão de programação.
    # São acionados apenas sob demanda via CLI (prefixo `agente <x> <tarefa>`)
    # ou pela API web (parâmetro agent= no POST /api/tasks).

    # 6. Validação final — SysOrchestrator apresenta o resumo ao usuário
    print(f"\n{YELLOW}═══ Validação final — SysOrchestrator ═══{RESET}\n")
    final_report = agents["sys"].run(
        f"{task_spec}\n\n"
        f"Valide o trabalho completo da equipe. "
        f"Arquitetura: {arch_report}. "
        f"Relatório do DevBuilder: {build_report}. "
        f"Relatório do OpsTester: {test_report}. "
        f"Revisão: {review_report}. "
        "Execute os comandos finais se necessário, faça commit se houver "
        "repositório Git e apresente o resumo executivo ao usuário."
    )

    print(f"\n{BOLD}{GREEN}═══════ RESUMO EXECUTIVO ═══════{RESET}")
    print(final_report)
    print(f"{BOLD}{GREEN}═════════════════════════════════{RESET}\n")


def main():
    # --- API REST + WebSocket (modo web) ---
    if len(sys.argv) > 1 and sys.argv[1].lower() == "--web":
        from web_api import run_api_server
        port = 8000
        if "--port" in sys.argv:
            port = int(sys.argv[sys.argv.index("--port") + 1])
        cfg = load_config()
        run_api_server(cfg, port=port)
        return

    # --- Interface visual ---
    if len(sys.argv) > 1 and sys.argv[1].lower() == "--ui":
        from jarvis_ui import run_ui
        run_ui()
        return

    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        if arg in ("help", "-h", "--help"):
            print(Banner)
            print("Modos disponíveis:")
            print("  python main.py              terminal interativo dos agentes")
            print("  python main.py setup        assistente de configuração inicial")
            print("  python main.py voices       lista as vozes disponíveis")
            print("  python main.py test         teste rápido do fluxo completo")
            print("  python main.py --web        API REST + WebSocket (controle remoto)")
            print("  python main.py --web --port 8000   API em outra porta")
            print("  python main.py --ui         interface visual animada")
            print()
            print("Comandos no terminal dos agentes: "
                  "help, status, limpar, tokens, memória, esquecer, "
                  "ativar/desativar hitl|iot|voz, navegar com meu navegador, "
                  "agente <nome> <tarefa>")
            return
        cfg = load_config()
        if arg == "setup":
            setup_wizard(cfg)
            return
        if arg == "voices":
            for v in get_available_voices():
                print(v)
            return
        if arg == "test":
            run_quick_test(cfg)
            return

    # --- Inicialização ---
    cfg = load_config()
    print(Banner)

    provider = cfg.get("llm_provider", "deepseek")
    if provider == "deepseek" and not cfg.get("deepseek_api_key"):
        print(f"{YELLOW}[AVISO]{RESET} API Key da DeepSeek não configurada.")
        print(f"{DIM}   Execute 'python main.py setup' para configurar{RESET}\n")
    elif provider == "openai" and not cfg.get("openai_api_key"):
        print(f"{YELLOW}[AVISO]{RESET} API Key da OpenAI não configurada.")
        print(f"{DIM}   Execute 'python main.py setup' para configurar{RESET}\n")
    elif provider == "groq" and not cfg.get("groq_api_key"):
        print(f"{YELLOW}[AVISO]{RESET} API Key da Groq não configurada.")
        print(f"{DIM}   Execute 'python main.py setup' para configurar{RESET}\n")
    elif provider == "gemini" and not cfg.get("gemini_api_key"):
        print(f"{YELLOW}[AVISO]{RESET} API Key da Gemini não configurada.")
        print(f"{DIM}   Execute 'python main.py setup' para configurar{RESET}\n")
    elif provider == "openrouter" and not cfg.get("openrouter_api_key"):
        print(f"{YELLOW}[AVISO]{RESET} API Key da OpenRouter não configurada.")
        print(f"{DIM}   Execute 'python main.py setup' para configurar{RESET}\n")
    elif provider == "ollama" and not cfg.get("ollama_base_url"):
        print(f"{YELLOW}[AVISO]{RESET} Ollama não configurado "
              f"(ollama_base_url).")
        print(f"{DIM}   Execute 'python main.py setup' para configurar{RESET}\n")
    elif provider == "custom" and not cfg.get("custom_api_key"):
        print(f"{YELLOW}[AVISO]{RESET} Chave do provedor customizado não "
              f"configurada (custom_api_key).")
        print(f"{DIM}   Execute 'python main.py setup' para configurar{RESET}\n")

    # Cria o time (SecMaster entra sob demanda)
    agents = {
        "res": researcher_agent(cfg),
        "arc": architect_agent(cfg),
        "dev": devbuilder_agent(cfg),
        "ops": opstester_agent(cfg),
        "review": codereviewer_agent(cfg),
        "sec": secmaster_agent(cfg),
        "doc": docwriter_agent(cfg),
        "data": dataanalyst_agent(cfg),
        "devops": devopsagent_agent(cfg),
        "forensic": forensicanalyzer_agent(cfg),
        "monitor": monitoragent_agent(cfg),
        "iot": iotagent_agent(cfg),
        "sys": sysorchestrator_agent(cfg),
    }

    provider = "Ollama (offline)" if cfg["llm_provider"] == "ollama" else "DeepSeek (online)"
    voice_status = "ligada" if cfg.get("use_voice", True) else "desligada"
    tools_mode = "Tools nativas" if cfg.get("use_native_tools", True) else "Parsing JSON"
    print(f"{DIM}  Cérebro: {provider}  |  Voz: {voice_status}  |  IA: {tools_mode}  |  Shell: {cfg.get('shell', 'cmd').upper()}{RESET}")
    hitl = cfg.get("hitl", True)
    print(f"{DIM}  Human-in-the-loop: {'ativo' if hitl else 'inativo'}  |  Digite 'ajuda' para comandos{RESET}\n")

    speak("Todos os sistemas online. Equipe pronta para servir, senhor.")

    # --- Terminal interativo ---
    while True:
        try:
            task = input(f"{BOLD}{CYAN}STARK> {RESET}").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{YELLOW}Encerrando...{RESET}")
            break
        if not task:
            continue

        # Comandos especiais
        action = handle_agent_command(task, agents, cfg)
        if action == "exit":
            speak("Desligando os sistemas. Até logo, senhor.")
            print(f"{GREEN}Sistema STARK encerrado.{RESET}")
            break
        if action == "done":
            continue

        # --- Roteamento por agente ---
        if task.lower().startswith("agente res "):
            agents["res"].run(task[len("agente res "):].strip())
        elif task.lower().startswith("agente arc "):
            agents["arc"].run(task[len("agente arc "):].strip())
        elif task.lower().startswith("agente dev "):
            agents["dev"].run(task[len("agente dev "):].strip())
        elif task.lower().startswith("agente ops "):
            agents["ops"].run(task[len("agente ops "):].strip())
        elif task.lower().startswith("agente sys "):
            agents["sys"].run(task[len("agente sys "):].strip())
        elif task.lower().startswith("agente sec "):
            agents["sec"].run(task[len("agente sec "):].strip())
        elif task.lower().startswith("agente review "):
            agents["review"].run(task[len("agente review "):].strip())
        elif task.lower().startswith("agente doc "):
            agents["doc"].run(task[len("agente doc "):].strip())
        elif task.lower().startswith("agente data "):
            agents["data"].run(task[len("agente data "):].strip())
        elif task.lower().startswith("agente devops "):
            agents["devops"].run(task[len("agente devops "):].strip())
        elif task.lower().startswith("agente forensic "):
            agents["forensic"].run(task[len("agente forensic "):].strip())
        elif task.lower().startswith("agente monitor "):
            agents["monitor"].run(task[len("agente monitor "):].strip())
        elif task.lower().startswith("agente iot "):
            agents["iot"].run(task[len("agente iot "):].strip())
        elif task.lower().startswith("pesquisa "):
            print(f"\n{YELLOW}═══ Researcher acionado ═══{RESET}\n")
            agents["res"].run(task[len("pesquisa "):].strip())
        elif task.lower().startswith("arquitetura "):
            print(f"\n{YELLOW}═══ Architect acionado ═══{RESET}\n")
            agents["arc"].run(task[len("arquitetura "):].strip())
        else:
            low_task = task.lower()

            # v4.3 — AGENTES SOB DEMANDA: isolados do fluxo padrão de
            # programação; rodam apenas com intenção estrita e exclusiva
            # (prefixo `agente <x>` acima, ou detecção clara abaixo).
            def _strict_match(keywords):
                """Verdade só quando TODAS as palavras-chave batem ou uma
                palavra-chave exclusiva domina a frase — evita disparo falso."""
                found = [k for k in keywords if k in low_task]
                if not found:
                    return None
                # intenção exclusiva: a maioria das palavras da tarefa indica
                # esta categoria (ex.: "analise o banco sqlite" -> forense)
                return found

            ON_DEMAND = [
                ("research", agents["res"], KEYWORDS_RESEARCH, "Researcher"),
                ("forensic", agents["forensic"], KEYWORDS_FORENSIC, "ForensicAnalyzer"),
                ("monitor", agents["monitor"], KEYWORDS_MONITOR, "MonitorAgent"),
                ("iot", agents["iot"], KEYWORDS_IOT, "IoTAgent"),
                ("devops", agents["devops"], KEYWORDS_DEVOPS, "DevOpsAgent"),
                ("doc", agents["doc"], KEYWORDS_DOC, "DocWriter"),
                ("data", agents["data"], KEYWORDS_DATA, "DataAnalyst"),
                ("sec", agents["sec"], KEYWORDS_SEC, "SecMaster"),
                ("review", agents["review"], KEYWORDS_REVIEW, "CodeReviewer"),
            ]
            # Intenção estrita e exclusiva: a tarefa deve conter várias
            # palavras da mesma categoria e poucas/pesquisa fora dela.
            dispatched = False
            for key, agent, keywords, name in ON_DEMAND:
                found = _strict_match(keywords)
                if found and len(found) >= 2 and len(found) >= len(low_task.split()) * 0.4:
                    print(f"\n{YELLOW}═══ Detecção de intenção exclusiva — {name} acionado ═══{RESET}\n")
                    agent.run(task)
                    dispatched = True
                    break
            if dispatched:
                continue

            # Fluxo padrão de programação (v4.3): refine → arc → dev → ops →
            # review → sec → sys. Researcher também entra aqui só quando a
            # tarefa exige levantamento explícito ("pesquise", "descubra").
            run_full_pipeline(agents, task)


def run_quick_test(cfg: dict):
    """Teste rápido: Architect projeta -> DevBuilder cria -> OpsTester testa -> SysOrchestrator valida."""
    print(f"{CYAN}=== Teste rápido do fluxo autônomo ==={RESET}\n")
    arc = architect_agent(cfg)
    arc.run("Projete de forma mínima um módulo com uma função soma(a, b).")

    dev = devbuilder_agent(cfg)
    dev.run("Crie um arquivo src/quick_test.py com uma função soma(a, b) que retorna a+b.")

    ops = opstester_agent(cfg)
    ops.run("Crie tests/test_quick_test.py importando soma de src.quick_test e execute com pytest.")

    sysag = sysorchestrator_agent(cfg)
    sysag.run("Valide o trabalho: leia src/quick_test.py e o resultado dos testes em tests/, confirme a qualidade e apresente o resumo.")


if __name__ == "__main__":
    main()
