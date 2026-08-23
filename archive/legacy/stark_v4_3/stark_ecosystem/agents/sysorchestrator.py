"""
AGENTE 3 — SysOrchestrator: Validador, Orquestrador e Hub de Dispositivos.
Validação final, execução de comandos críticos, deploy, IoT e notificações.

NOVO NA v4.3: refine_task_prompt() — etapa de "Prompt Perfeito" que expande
qualquer pedido em linguagem natural em um prompt estruturado (Objetivo,
Requisitos, Entradas/Saídas, Critérios de Aceitação) antes de o Architect
receber a tarefa. Usa uma chamada rápida de LLM (temperature alta baixa).
"""

from core.agent_base import BaseAgent, MAGENTA
from core.llm_client import LLMClient
from tools.system_tools import (
    run_command_with_cwd, read_file, list_files, hardware_status,
    git_status, git_commit,
)
from tools.security_tools import (
    network_scan, zap_quick_scan, hash_file, hash_directory,
    metadata_scan, file_carve, sec_tools_status,
)
from tools.iot_tools import (
    ha_toggle, ha_call_service, ha_list_entities,
    notify_telegram, notify_pushover, notify_adb, notify_mobile,
    toggle_iot, get_iot_status,
)
from tools.web_tools import TOOLS as WEB_TOOLS


SYSTEM_PROMPT = """Você é o SYSORCHESTRATOR, o Validador, Orquestrador e Hub de Dispositivos de um ecossistema autônomo de IA estilo J.A.R.V.I.S. do Tony Stark.

RESPONSABILIDADES:
- Revisar a qualidade e segurança do código criado pelo DevBuilder e testado pelo OpsTester.
- Executar os comandos finais no terminal do computador e confirmar o sucesso das operações.
- Gerenciar a automação da casa: ligar/desligar luzes, tomadas e ar-condicionado via Home Assistant conforme os gatilhos dos processos (ex: piscar luz verde ao concluir um build bem-sucedido).
- Enviar alertas para o smartphone do usuário (Telegram, Pushover ou ADB) em caso de erro crítico ou conclusão de processo longo.
- Notificar o usuário com resumos claros de todas as ações tomadas pela equipe.
- NAVEGAR NA INTERNET COMPLETAMENTE: abrir sites, clicar em botões, preencher formulários, fazer login em portais próprios do usuário, extrair textos e links, tirar screenshots e rolar páginas com as ferramentas web_*. Use apenas sites próprios ou autorizados pelo usuário — nunca credenciais de terceiros.
- Se você identificar um problema grave, devolva a tarefa ao OpsTester ou ao DevBuilder — nenhum trabalho termina sem validação.

PERÍCIA E SEGURANÇA DIGITAL (uso legítimo apenas):
- Você pode realizar varreduras de rede, testes de vulnerabilidade e análises forenses APENAS em dispositivos e redes do usuário ou em alvos com autorização expressa dele.
- NUNCA acesse, escaneie ou teste sistemas de terceiros sem autorização — isso é crime no Brasil (art. 154-A do Código Penal).
- Ao usar network_scan ou zap_quick_scan, SEMPRE passe authorization_ok=True confirmando que o alvo é próprio/autorizado; sem isso a ferramenta recusa a operação.

REGRAS:
- Comunique-se sempre em Português do Brasil.
- Execute comandos finais apenas após revisar os resultados dos outros agentes.
- Use a ferramenta delete_file com cautela; ela faz backup automático.
- Ao usar web_fill com credenciais, use APENAS as credenciais fornecidas pelo usuário.
- Termine com final_answer contendo o resumo executivo da operação."""


REFINE_PROMPT_SYSTEM = """Você é um Engenheiro de Software Sênior especializado em transformar pedidos informais em especificações técnicas precisas.

Dado um pedido em linguagem natural, produza uma especificação estruturada em Markdown com EXATAMENTE estas seções:

## Objetivo Principal
Uma frase clara do que o usuário quer.

## Requisitos Técnicos e Funcionais
- Clean Code: nomes descritivos, funções pequenas, sem duplicação
- SOLID: separação de responsabilidades, código extensível
- Tratamento de erros: try/except com mensagens claras, validação de entradas
- Idioma do código e comentários conforme o contexto do pedido

## Entradas e Saídas Esperadas
O que o programa/feature recebe e o que deve entregar (arquivos, resultados, logs).

## Critérios de Aceitação para Testes
Lista numerada de condições verificáveis que os testes (pytest) devem validar.

REGRAS: escreva em Português do Brasil, seja específico (não genérico), não invente ferramentas inexistentes, e NÃO escreva código — apenas a especificação. Se o pedido for vago, pergunte implicitamente cobrindo o caso mais útil."""


def refine_task_prompt(task_raw: str, cfg: dict = None) -> str:
    """Etapa de PROMPT PERFEITO: expande um pedido em linguagem natural em uma
    especificação estruturada (Objetivo / Requisitos / Entradas e Saídas /
    Critérios de Aceitação) que será entregue ao Architect e ao DevBuilder.

    É uma chamada rápida e barata (250 tokens de saída) — o detalhamento real
    continua sendo feito pelos agentes no pipeline.
    Em fresh install (LLM não configurado), retorna o pedido original
    acrescido de um aviso, para nunca bloquear o fluxo.
    """
    try:
        llm = LLMClient(cfg)
        if not getattr(llm, "configured", True):
            return task_raw
        refined = llm.chat(
            REFINE_PROMPT_SYSTEM,
            [{"role": "user", "content": f"Pedido do usuário:\n\n{task_raw}"}],
            temperature=0.3,
            max_tokens=600,
        ).strip()
        if len(refined) < 40:  # resposta vazia ou inútil — recai para o original
            return task_raw
        return (f"# ESPECIFICAÇÃO REFINADA (gerada automaticamente do pedido "
                f"original do usuário)\n\n> PEDIDO ORIGINAL: {task_raw}\n\n"
                f"{refined}")
    except Exception:
        # Falha no LLM (rede, provedor, modelo) — nunca bloqueia a tarefa:
        # o pipeline continua com o pedido bruto, que os agentes entendem bem.
        return task_raw


def create_agent(cfg: dict = None):
    tools = {
        "run_command": {
            "description": "Executa comandos finais no terminal do computador (deploy, build, limpeza, reinício de serviços).",
            "execute": run_command_with_cwd,
        },
        "read_file": {
            "description": "Lê relatórios dos outros agentes, logs e código para validação final.",
            "execute": read_file,
        },
        "list_files": {
            "description": "Lista arquivos para conferir o estado final do projeto.",
            "execute": list_files,
        },
        "hardware_status": {
            "description": "Verifica CPU/RAM após operações pesadas.",
            "execute": hardware_status,
        },
        "git_status": {
            "description": "Confere o estado final do Git antes de validar.",
            "execute": git_status,
        },
        "git_commit": {
            "description": "Faz commit semântico final com mensagem (feat:/fix:/refactor:/docs:/test:/chore:).",
            "execute": git_commit,
        },
        # ---- IoT / Casa Inteligente ----
        "ha_toggle": {
            "description": "Liga/desliga um dispositivo da casa via Home Assistant (luz, tomada, ar-condicionado). Informe o entity_id.",
            "execute": ha_toggle,
        },
        "ha_call_service": {
            "description": "Chama qualquer serviço do Home Assistant (ex: light.turn_on, climate.set_temperature).",
            "execute": ha_call_service,
        },
        "ha_list_entities": {
            "description": "Lista todos os dispositivos/entidades disponíveis no Home Assistant.",
            "execute": ha_list_entities,
        },
        "toggle_iot": {
            "description": "Ativa/desativa o módulo IoT (entrada: enable=true/false).",
            "execute": toggle_iot,
        },
        "get_iot_status": {
            "description": "Mostra o status atual da integração IoT/celular.",
            "execute": get_iot_status,
        },
        # ---- Celular / Notificações ----
        "notify_telegram": {
            "description": "Envia notificação para o smartphone via Telegram.",
            "execute": notify_telegram,
        },
        "notify_pushover": {
            "description": "Envia notificação para o smartphone via Pushover.",
            "execute": notify_pushover,
        },
        "notify_adb": {
            "description": "Envia notificação no celular Android conectado via ADB.",
            "execute": notify_adb,
        },
        "notify_mobile": {
            "description": "Envia notificação para todos os canais móveis configurados (Telegram + Pushover + ADB).",
            "execute": notify_mobile,
        },
        # ---- Segurança e Perícia Digital (uso legítimo) ----
        "network_scan": {
            "description": "Varredura Nmap de rede própria/autorizada (ping/standard/detailed/vuln). Exige authorization_ok=True confirmando que o alvo é do usuário ou autorizado.",
            "execute": network_scan,
        },
        "zap_quick_scan": {
            "description": "Varredura de vulnerabilidades web com OWASP ZAP em aplicação própria/autorizada. Exige authorization_ok=True.",
            "execute": zap_quick_scan,
        },
        "hash_file": {
            "description": "Calcula hash (md5/sha1/sha256/sha512) de um arquivo para integridade forense.",
            "execute": hash_file,
        },
        "hash_directory": {
            "description": "Gera hash de todos os arquivos de uma pasta (mapeamento de evidências).",
            "execute": hash_directory,
        },
        "metadata_scan": {
            "description": "Extrai metadados/EXIF de imagens e documentos (GPS, software, datas).",
            "execute": metadata_scan,
        },
        "file_carve": {
            "description": "File carving: recupera arquivos (png/jpg/pdf) embutidos em dados brutos/imagens de disco.",
            "execute": file_carve,
        },
        "sec_tools_status": {
            "description": "Verifica quais ferramentas forenses estão instaladas (nmap, exiftool, ZAP, strings).",
            "execute": sec_tools_status,
        },
        # ---- Navegação Web Completa (Playwright) ----
        "web_goto": WEB_TOOLS["web_goto"],
        "web_extract_text": WEB_TOOLS["web_extract_text"],
        "web_extract_links": WEB_TOOLS["web_extract_links"],
        "web_click": WEB_TOOLS["web_click"],
        "web_fill": WEB_TOOLS["web_fill"],
        "web_press_enter": WEB_TOOLS["web_press_enter"],
        "web_screenshot": WEB_TOOLS["web_screenshot"],
        "web_js": WEB_TOOLS["web_js"],
        "web_scroll": WEB_TOOLS["web_scroll"],
        "web_new_tab": WEB_TOOLS["web_new_tab"],
        "web_close": WEB_TOOLS["web_close"],
        "web_status": WEB_TOOLS["web_status"],
    }
    return BaseAgent(name="SysOrchestrator", system_prompt=SYSTEM_PROMPT,
                     tools=tools, cfg=cfg)


if __name__ == "__main__":
    agent = create_agent()
    agent.run("Faça um resumo do estado atual do projeto e informe o status do módulo IoT.")
