"""
API REST + WebSocket do STARK Ecosystem.

Expõe o orquestrador de agentes via HTTP/WebSocket para controle remoto
pelo navegador ou aplicativos móveis.

v4.3 — pipeline padrão ENXUTO para programação: refine (SysOrchestrator)
-> arquitetura -> desenvolvimento -> testes -> revisao -> seguranca ->
executivo. Os agentes especializados (research, doc, data, devops, forensic,
monitor, iot) rodam apenas sob demanda via parâmetro agent=.

Endpoints:
    GET  /api/status            -> estado do sistema e provedor configurado
    POST /api/tasks             -> envia uma tarefa (fila assíncrona)
    GET  /api/tasks             -> lista tarefas recentes
    GET  /api/tasks/{id}        -> detalhes e STATUS POR ETAPA da tarefa
    POST /api/tasks/{id}/cancel -> cancela uma tarefa em andamento
    WS   /ws/events             -> eventos em tempo real (etapas, logs,
                                   conclusão) — ideal para interface web

Execução em FILA ASSÍNCRONA: tarefas entram numa BackgroundTasks do FastAPI
e rodam em threads isoladas; o WebSocket transmite eventos por etapa
(research -> architect -> build -> test -> review -> executive) sem travar
a API. Cada tarefa tem status individual por etapa.

Uso:
    python main.py --web --port 8000
"""

import json
import time
import uuid
import sys
import os
import threading
import queue

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from core.config import load_config
from core.agent_base import (RESET, CYAN, DIM)

from agents.researcher import create_agent as researcher_agent
from agents.architect import create_agent as architect_agent
from agents.devbuilder import create_agent as devbuilder_agent
from agents.opstester import create_agent as opstester_agent
from agents.codereviewer import create_agent as codereviewer_agent
from agents.secmaster import create_agent as secmaster_agent
from agents.docwriter import create_agent as docwriter_agent
from agents.dataanalyst import create_agent as dataanalyst_agent
from agents.devopsagent import create_agent as devopsagent_agent
from agents.forensicanalyzer import create_agent as forensicanalyzer_agent
from agents.monitoragent import create_agent as monitoragent_agent
from agents.iotagent import create_agent as iotagent_agent
from agents.sysorchestrator import create_agent as sysorchestrator_agent
from agents.sysorchestrator import refine_task_prompt

from main import (KEYWORDS_SEC, KEYWORDS_DEVOPS, KEYWORDS_DOC, KEYWORDS_DATA,
                  KEYWORDS_REVIEW, KEYWORDS_FORENSIC, KEYWORDS_MONITOR,
                  KEYWORDS_IOT, KEYWORDS_RESEARCH)

# ---------------------------------------------------------------------------
# Fila assíncrona + store de tarefas + broadcast WebSocket
# ---------------------------------------------------------------------------
TASKS: dict[str, dict] = {}
WS_CLIENTS: list[WebSocket] = []
TASK_QUEUE = queue.Queue()      # tarefas aguardando execução
# v4.3 — pipeline padrão enxuto (programação):
# refine -> arquitetura -> desenvolvimento -> testes -> revisao -> seguranca -> executivo
# Os estágios restantes existem para manter compatibilidade com clientes v4.2
# e para o fluxo sob demanda (agent= na criação da tarefa).
STAGE_ORDER = ["refine", "arquitetura", "desenvolvimento", "testes",
               "revisao", "seguranca", "executivo"]
_STAGES_LEGACY = {"pesquisa", "forense", "monitoramento", "iot",
                  "documentacao", "infra"}

# flags de cancelamento por tarefa
_CANCEL_FLAGS: dict[str, dict] = {}


def _cancelled(task_id: str) -> bool:
    return _CANCEL_FLAGS.get(task_id, {}).get("cancelled", False)


async def broadcast(event: dict) -> None:
    for client in list(WS_CLIENTS):
        try:
            await client.send_text(json.dumps(event, ensure_ascii=False))
        except Exception:
            pass


# Intercepta os prints dos agentes para gerar eventos em tempo real
_original_print = print


def _stark_print(*args, **kwargs):
    try:
        text = " ".join(str(a) for a in args)
        import asyncio
        loop = asyncio.get_event_loop()
        if loop.is_running():
            loop.create_task(broadcast({"type": "agent_log", "content": text}))
        else:
            pass
    except Exception:
        pass
    _original_print(*args, **kwargs)


# ---------------------------------------------------------------------------
# FastAPI
# ---------------------------------------------------------------------------
app = FastAPI(title="STARK Ecosystem API", version="4.3")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TaskRequest(BaseModel):
    task: str
    agent: Optional[str] = None      # "dev", "ops", "sec", "sys", "research",
                                     # "architect", "review", "doc", "data",
                                     # "devops" ou null (auto)
    hitl: bool = True                 # confirmação de ações sensíveis
    authorization_note: Optional[str] = None


@app.on_event("startup")
async def startup():
    global AGENTS, CFG
    try:
        print("[startup] iniciando API...")
        CFG = load_config()
        AGENTS = {
            "research": researcher_agent(CFG),
            "architect": architect_agent(CFG),
            "dev": devbuilder_agent(CFG),
            "ops": opstester_agent(CFG),
            "review": codereviewer_agent(CFG),
            "sec": secmaster_agent(CFG),
            "forensic": forensicanalyzer_agent(CFG),
            "monitor": monitoragent_agent(CFG),
            "iot": iotagent_agent(CFG),
            "doc": docwriter_agent(CFG),
            "data": dataanalyst_agent(CFG),
            "devops": devopsagent_agent(CFG),
            "sys": sysorchestrator_agent(CFG),
        }
        # Processador da fila em thread dedicada — sempre ativo. Tarefas sem
        # credencial configurada falham com mensagem clara de configuração.
        threading.Thread(target=_worker, daemon=True).start()
        if not _has_api_key(CFG):
            print("")
            print("!!! ATENÇÃO: nenhuma chave de API configurada.")
            print("    A API web está ativa, mas os agentes NÃO funcionarão até que")
            print("    você configure o provedor (python main.py setup ou edite")
            print("    stark_config.json / crie um .env com DEEPSEEK_API_KEY=xxx).")
            print("")
            CFG["_no_api_key"] = True
            # cria agentes falsos que retornam erro de configuração ao serem usados
            _dummy = _unconfigured_agent()
            for name in list(AGENTS):
                AGENTS[name] = _dummy
        print("[startup] API pronta. Agentes:", list(AGENTS.keys()))
    except Exception as exc:  # noqa: BLE001
        print(f"[startup] ERRO na inicialização: {exc}")
        raise


def _has_api_key(cfg: dict) -> bool:
    """Verifica se alguma chave de API está configurada (JSON, .env ou env)."""
    for key in ("deepseek_api_key", "openai_api_key", "groq_api_key",
                "gemini_api_key", "openrouter_api_key", "custom_api_key"):
        if cfg.get(key):
            return True
    if os.environ.get("OPENAI_API_KEY") or os.environ.get("STARK_API_KEY"):
        return True
    if os.path.exists(os.path.join(PROJECT_DIR, ".env")):
        return True
    return False


def _unconfigured_agent():
    """Agente substituto quando nenhuma chave de API está configurada."""
    class _Dummy:
        def run(self, task: str) -> str:
            return ("Nenhuma chave de API configurada. Configure o provedor "
                    "com 'python main.py setup' ou edite stark_config.json / "
                    ".env (DEEPSEEK_API_KEY, OPENAI_API_KEY etc.).")
        @property
        def token_report(self):
            return ""
    return _Dummy()




def _run_agent(agent_name: str, task: str, task_id: str,
               stage: str, description: str) -> str:
    """Roda um agente registrando a etapa."""
    if _cancelled(task_id):
        raise InterruptedError("Tarefa cancelada pelo usuário.")
    TASKS[task_id]["stages"][stage] = {
        "status": "running", "description": description,
        "started_at": time.time(),
    }
    asyncio.get_event_loop().create_task(
        broadcast({"type": "stage_start", "task_id": task_id,
                   "stage": stage, "description": description})) \
        if False else None
    # evento síncrono (thread fora do loop) — usa run_coroutine_threadsafe
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = None
    try:
        result = AGENTS[agent_name].run(task)
        TASKS[task_id]["stages"][stage].update({
            "status": "done", "finished_at": time.time(),
            "result_preview": result[:500] if isinstance(result, str) else "",
        })
        event = {"type": "stage_done", "task_id": task_id, "stage": stage,
                 "preview": (result[:500] if isinstance(result, str) else "")}
        if loop is not None and loop.is_running():
            asyncio.run_coroutine_threadsafe(broadcast(event), loop)
        return result
    except InterruptedError:
        TASKS[task_id]["stages"][stage].update({"status": "cancelled",
                                                "finished_at": time.time()})
        raise
    except Exception as e:
        TASKS[task_id]["stages"][stage].update({"status": "error",
                                                "error": str(e),
                                                "finished_at": time.time()})
        raise


def _detect_stage(task: str) -> str:
    """Mantida para compatibilidade — a web_api v4.3 usa o pipeline enxuto
    para o fluxo padrão e o parâmetro agent= para os sob demanda."""
    t = task.lower()
    if any(k in t for k in KEYWORDS_DATA):
        return "analise_dados"
    if any(k in t for k in KEYWORDS_DOC):
        return "documentacao"
    if any(k in t for k in KEYWORDS_DEVOPS):
        return "infra"
    return "construcao"


def _full_pipeline(task: str, task_id: str) -> str:
    """v4.3 — Pipeline ENXUTO padrão com status por etapa:
    0. refine (SysOrchestrator: Prompt Perfeito)
    1. arquitetura (Architect -> ARQUITETURA.md)
    2. desenvolvimento (DevBuilder)
    3. testes (OpsTester: pytest + loop de correção)
    4. revisao (CodeReviewer -> REVIEW.md)
    5. seguranca (SecMaster: static_code_analysis + parecer)
    6. executivo (SysOrchestrator: resumo final)

    Os agentes especializados (research, doc, data, devops, forensic,
    monitor, iot) NÃO rodam aqui — são acionados sob demanda via
    parâmetro agent= no POST /api/tasks."""
    import asyncio
    loop = None
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        pass

    def emit_stage(event: dict):
        if loop is not None and loop.is_running():
            asyncio.run_coroutine_threadsafe(broadcast(event), loop)

    TASKS[task_id]["stages"] = {s: {"status": "pending"} for s in STAGE_ORDER}
    emit_stage({"type": "pipeline_start", "task_id": task_id,
                "stage_order": STAGE_ORDER})

    # 0. PROMPT PERFEITO — refinamento automático na entrada (novo v4.3)
    refined = refine_task_prompt(task) if "refine" in TASKS[task_id]["stages"] else task
    if refined != task:
        if "refine" in TASKS[task_id]["stages"]:
            TASKS[task_id]["stages"]["refine"].update({"status": "done",
                                                       "result_preview": refined[:200]})
            emit_stage({"type": "stage_done", "task_id": task_id,
                        "stage": "refine", "preview": refined[:200]})
    # A especificação refinada alimenta todos os agentes do pipeline
    task_spec = refined

    # 1. Arquitetura — Architect com a especificação refinada
    if _cancelled(task_id):
        raise InterruptedError("Tarefa cancelada.")
    TASKS[task_id]["stages"]["arquitetura"]["status"] = "running"
    emit_stage({"type": "stage_start", "task_id": task_id,
                "stage": "arquitetura"})
    arqu = None
    try:
        arqu = AGENTS["architect"].run(task_spec)
        TASKS[task_id]["stages"]["arquitetura"].update({"status": "done",
                                                        "result_preview": arqu[:500]})
        emit_stage({"type": "stage_done", "task_id": task_id,
                    "stage": "arquitetura", "preview": arqu[:500]})
    except InterruptedError:
        TASKS[task_id]["stages"]["arquitetura"]["status"] = "cancelled"
        raise
    except Exception as e:
        TASKS[task_id]["stages"]["arquitetura"].update({"status": "error",
                                                        "error": str(e)})

    # 2. Desenvolvimento — DevBuilder com a especificação
    if _cancelled(task_id):
        raise InterruptedError("Tarefa cancelada.")
    TASKS[task_id]["stages"]["desenvolvimento"]["status"] = "running"
    emit_stage({"type": "stage_start", "task_id": task_id,
                "stage": "desenvolvimento"})
    try:
        build = AGENTS["dev"].run(
            f"{task_spec}\n\nArquitetura definida pelo Architect: {arqu}")
        TASKS[task_id]["stages"]["desenvolvimento"].update({"status": "done",
                                                            "result_preview": build[:500]})
        emit_stage({"type": "stage_done", "task_id": task_id,
                    "stage": "desenvolvimento", "preview": build[:500]})
    except InterruptedError:
        TASKS[task_id]["stages"]["desenvolvimento"]["status"] = "cancelled"
        raise
    except Exception as e:
        TASKS[task_id]["stages"]["desenvolvimento"].update({"status": "error",
                                                            "error": str(e)})
        build = f"[falha no desenvolvimento: {e}]"

    # 3. Testes — pytest + loop de correção até aprovação (padrão v4.3)
    if _cancelled(task_id):
        raise InterruptedError("Tarefa cancelada.")
    TASKS[task_id]["stages"]["testes"]["status"] = "running"
    emit_stage({"type": "stage_start", "task_id": task_id, "stage": "testes"})
    try:
        tests = AGENTS["ops"].run(
            f"{task_spec}\n\n"
            f"Arquitetura: {arqu}\n\n"
            f"Avalie e teste o trabalho do DevBuilder. "
            f"Relatório dele: {build}. "
            "Crie e execute testes automatizados (pytest). Se houver falha, "
            "corrija o código e teste de novo até aprovação.")
        TASKS[task_id]["stages"]["testes"].update({"status": "done",
                                                   "result_preview": tests[:500]})
        emit_stage({"type": "stage_done", "task_id": task_id,
                    "stage": "testes", "preview": tests[:500]})
    except InterruptedError:
        TASKS[task_id]["stages"]["testes"]["status"] = "cancelled"
        raise
    except Exception as e:
        TASKS[task_id]["stages"]["testes"].update({"status": "error",
                                                   "error": str(e)})
        tests = f"[testes falharam: {e}]"

    # 4. Revisão de código — CodeReviewer gera REVIEW.md (padrão v4.3)
    if True:
        if _cancelled(task_id):
            raise InterruptedError("Tarefa cancelada.")
        TASKS[task_id]["stages"]["revisao"]["status"] = "running"
        emit_stage({"type": "stage_start", "task_id": task_id,
                    "stage": "revisao"})
        try:
            rev = AGENTS["review"].run(
                f"{task_spec}\n\nArquitetura: {arqu}\n\n"
                f"Revise o trabalho do DevBuilder (qualidade, Clean Code, "
                f"SOLID) e gere o arquivo REVIEW.md. Relatório do Dev: {build}")
            TASKS[task_id]["stages"]["revisao"].update({"status": "done",
                                                        "result_preview": rev[:500]})
            emit_stage({"type": "stage_done", "task_id": task_id,
                        "stage": "revisao", "preview": rev[:500]})
        except Exception:
            TASKS[task_id]["stages"]["revisao"]["status"] = "skipped"

    # 5. Segurança — static_code_analysis + parecer (padrão v4.3)
    if True:
        if _cancelled(task_id):
            raise InterruptedError("Tarefa cancelada.")
        TASKS[task_id]["stages"]["seguranca"]["status"] = "running"
        emit_stage({"type": "stage_start", "task_id": task_id,
                    "stage": "seguranca"})
        try:
            sec = AGENTS["sec"].run(
                f"{task_spec}\n\nArquitetura: {arqu}\n\n"
                f"Execute static_code_analysis no código produzido, corrija "
                f"as vulnerabilidades encontradas no código do projeto (se "
                f"houver) e gere o parecer de segurança. Relatório do Dev: {build}")
            TASKS[task_id]["stages"]["seguranca"].update({"status": "done",
                                                          "result_preview": sec[:500]})
            emit_stage({"type": "stage_done", "task_id": task_id,
                        "stage": "seguranca", "preview": sec[:500]})
        except Exception:
            TASKS[task_id]["stages"]["seguranca"]["status"] = "skipped"

    # NOTA v4.3: os estágios on-demand (pesquisa, doc, data, devops, forense,
    # monitor, iot) NÃO rodam no pipeline padrão — acione-os pelo parâmetro
    # agent= no POST /api/tasks ou pelo prefixo `agente <x>` no CLI.

    # 6. Resumo executivo — SysOrchestrator apresenta o resultado final
    if _cancelled(task_id):
        raise InterruptedError("Tarefa cancelada.")
    TASKS[task_id]["stages"]["executivo"]["status"] = "running"
    emit_stage({"type": "stage_start", "task_id": task_id,
                "stage": "executivo"})
    try:
        result = AGENTS["sys"].run(
            f"{task_spec}\n\n"
            f"Valide o trabalho completo da equipe. "
            f"Arquitetura: {arqu}. "
            f"Relatório do DevBuilder: {build}. "
            f"Relatório do OpsTester: {tests}. "
            "Execute os comandos finais se necessário, faça commit se houver "
            "Git e apresente o resumo executivo.")
        TASKS[task_id]["stages"]["executivo"].update({"status": "done",
                                                      "result_preview": result[:500]})
        emit_stage({"type": "stage_done", "task_id": task_id,
                    "stage": "executivo", "preview": result[:500]})
        return result
    except InterruptedError:
        TASKS[task_id]["stages"]["executivo"]["status"] = "cancelled"
        raise
    except Exception as e:
        TASKS[task_id]["stages"]["executivo"].update({"status": "error",
                                                      "error": str(e)})
        return f"Erro no resumo executivo: {e}"


def _run_single_agent(agent_name: str, task: str, task_id: str) -> str:
    """Executa apenas o agente solicitado."""
    TASKS[task_id]["stages"] = {agent_name: {"status": "running",
                                             "description": f"Agente {agent_name}"}}
    try:
        result = AGENTS[agent_name].run(task)
        TASKS[task_id]["stages"][agent_name]["status"] = "done"
        return result
    except Exception as e:
        TASKS[task_id]["stages"][agent_name].update({"status": "error",
                                                     "error": str(e)})
        return f"Erro: {e}"


def _worker() -> None:
    """Processador da fila: pega tarefas e as executa."""
    print("[worker] processador da fila iniciado (thread OK)")
    while True:
        try:
            task_id, agent_name, task = TASK_QUEUE.get(timeout=1)
            try:
                if agent_name and agent_name != "auto":
                    result = _run_single_agent(agent_name, task, task_id)
                else:
                    result = _full_pipeline(task, task_id)
                TASKS[task_id].update({"status": "done", "result": result,
                                       "finished_at": time.time()})
                import asyncio
                loop = None
                try:
                    loop = asyncio.get_event_loop()
                except RuntimeError:
                    pass
                if loop is not None and loop.is_running():
                    asyncio.run_coroutine_threadsafe(
                        broadcast({"type": "task_done", "task_id": task_id,
                                   "result": result}), loop)
            except InterruptedError:
                TASKS[task_id].update({"status": "cancelled",
                                       "result": "Tarefa cancelada.",
                                       "finished_at": time.time()})
                import asyncio
                loop = None
                try:
                    loop = asyncio.get_event_loop()
                except RuntimeError:
                    pass
                if loop is not None and loop.is_running():
                    asyncio.run_coroutine_threadsafe(
                        broadcast({"type": "task_cancelled",
                                   "task_id": task_id}), loop)
            except Exception as exc:
                TASKS[task_id].update({"status": "error",
                                       "result": str(exc),
                                       "finished_at": time.time()})
                import asyncio
                loop = None
                try:
                    loop = asyncio.get_event_loop()
                except RuntimeError:
                    pass
                if loop is not None and loop.is_running():
                    asyncio.run_coroutine_threadsafe(
                        broadcast({"type": "task_error", "task_id": task_id,
                                   "error": str(exc)}), loop)
        except queue.Empty:
            time.sleep(0.5)


@app.post("/api/tasks")
def create_task(req: TaskRequest, background_tasks: BackgroundTasks):
    task_id = str(uuid.uuid4())[:8]
    TASKS[task_id] = {
        "id": task_id, "task": req.task, "agent": req.agent or "auto",
        "status": "queued",
        "stages": {},
        "created_at": time.time(), "result": None,
    }
    _CANCEL_FLAGS[task_id] = {"cancelled": False}
    TASK_QUEUE.put((task_id, req.agent or "auto", req.task))
    return {"ok": True, "task_id": task_id, "status": "queued"}


@app.post("/api/tasks/{task_id}/cancel")
def cancel_task(task_id: str):
    if task_id in TASKS and TASKS[task_id]["status"] in ("running", "queued"):
        _CANCEL_FLAGS.setdefault(task_id, {})["cancelled"] = True
        TASKS[task_id]["status"] = "cancelled"
        return {"ok": True, "message": "Cancelamento solicitado."}
    return {"ok": False, "error": "Tarefa não encontrada ou já finalizada."}


@app.get("/api/health")
def get_health():
    return {"threads": [f"{t.name}:{t.is_alive()}" for t in threading.enumerate()],
            "queue_size": TASK_QUEUE.qsize()}


@app.get("/api/status")
def get_status():
    return {
        "ok": True,
        "version": "4.3",
        "provider": CFG.get("llm_provider", "deepseek"),
        "voice": CFG.get("use_voice", True),
        "hitl": CFG.get("hitl", True),
        "agents": list(AGENTS.keys()),
        "queue_size": TASK_QUEUE.qsize(),
    }


@app.get("/api/tasks")
def list_tasks(limit: int = 20):
    items = sorted(TASKS.values(), key=lambda t: t["created_at"], reverse=True)
    out = []
    for t in items[:limit]:
        entry = dict(t)
        # resumo das etapas
        entry["stage_summary"] = {s: v.get("status") for s, v in
                                  t.get("stages", {}).items() if v.get("status")}
        out.append(entry)
    return {"tasks": out}


@app.get("/api/tasks/{task_id}")
def get_task(task_id: str):
    if task_id in TASKS:
        t = TASKS[task_id]
        entry = dict(t)
        entry["stage_details"] = t.get("stages", {})
        return entry
    return {"error": "Tarefa não encontrada."}


class ChatRequest(BaseModel):
    message: str
    agent: Optional[str] = None  # "sys" padrão; pode ser "research", "sec" etc.


@app.post("/api/chat")
async def chat(req: ChatRequest):
    """Conversa direta com um agente (sem pipeline), com rastreamento de
    tokens. Ideal para interface web simples."""
    name = req.agent or "sys"
    if name not in AGENTS:
        return {"ok": False, "error": f"Agente desconhecido: {name}"}
    try:
        result = AGENTS[name].run(req.message)
        return {"ok": True, "agent": name, "reply": result,
                "tokens": getattr(AGENTS[name].llm, "token_report", "")}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@app.websocket("/ws/events")
async def ws_events(ws: WebSocket):
    await ws.accept()
    WS_CLIENTS.append(ws)
    try:
        while True:
            await ws.receive_text()  # mantém conexão; eventos entram por broadcast
    except WebSocketDisconnect:
        WS_CLIENTS.remove(ws)


# ---------------------------------------------------------------------------
# Execução direta: python main.py --web
# ---------------------------------------------------------------------------

def run_api_server(cfg: dict, port: int = 8000):
    import uvicorn
    print(f"{CYAN}=== STARK API REST + WebSocket ==={RESET}")
    print(f"{DIM}  Servidor em http://localhost:{port}{RESET}")
    print(f"{DIM}  WebSocket em ws://localhost:{port}/ws/events{RESET}")
    uvicorn.run(app, host="0.0.0.0", port=port, log_level="warning")


if __name__ == "__main__":
    run_api_server(load_config())
